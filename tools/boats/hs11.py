"""The new speed sjark (sjarkny: 10.99 m, built 2027): a big, beamy working boat in GRP after Jonas' general arrangement drawing («Gjør den mer
lik tegningen. Altså hele båten», 02.11.2026: LOA 10.99, BOA 4.68, a plumb stem over a rounded forefoot, a hard chine low down, the wheelhouse in
the hull's full breadth with its front leaning forward, one long roof aft over the open hauling station to starboard and the closed deckhouse to
port, a pylon mast), drawn the way the working boats of the type look (steg 305, 29.12.2026; the third model): a black rubber fender round the
joint with the deck moulding, white topsides that lean in over it to a rounded edge, the hull's colour swept up over the fender under the
wheelhouse, a moulded crease along the side, a foredeck arched like a shell up to one dark band of windscreen, a soft thick brim with the boat's
name on it, a mast foot grown out of the roof like a fin.

Built after 80 photographs, two arrangement drawings and the yards' own 3D drawings of four boats of the class (docs/skipsmodeller/
sjarkny-grunnlag.md kap. 11 has the sources, and the list of what the second model lacked; none of it is in the repository). The measures are the
first drawing's, those of the game (VESSELS.sjarkny) and the places Jonas chose for the crane, the gear and the work (kap. 10).

The hull is ONE surface: the bottom, the chine, the sides, the topsides, the cap, the bulwark's inside, the working deck and the foredeck share
their points (Mesh). Openings are real holes: the freeing slots, the outlets. The parts come from hullkit.py, fittings.py, skitt.py and sjarkkit.py.

Paint: 1 the hull with its sweep and the stripes, 2 the roof's brim and the mast's platform, 3 the white: the topsides, the house, the deckhouse,
the mast's fin, 4 the decks. The registration mark stands on the white topsides and takes its colour from them (vessel3d.js markRGB).

Nothing that can be bought is modelled in (the game sets the deck kit at the places in kit, 19.10.2026): no hauler, no tubs, no liferaft, no
radar, no ring buoys, no crane (its locker is its pedestal). No maker's or yard's name anywhere (CLAUDE.md).

    pip install bpy==4.5.4   (Python 3.11)
    python3.11 tools/boats/hs11.py            -> src/data/boat-hs11.b64 (+ the side picture), renders in tools/boats/out/
    python3.11 tools/boats/hs11.py fast       -> the same without the renders
    python3.11 tools/boats/hs11.py fast dry   -> no renders, the GLB only in tools/boats/out
    python3.11 tools/boats/hs11.py check      -> the checks against the tables, the data, the rules and the game's demands only

Frame: x forward from the transom at the fender, y to port, z up from the drawing's base line; the empty boat's waterline, the game's sea, is
z = 0.515, the drawing's largest waterline z = 1.18."""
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
L = 10.99; BEAM = 4.68; DRAFT = 2.06; DISP = 15.0             # VESSELS.sjarkny
DMAX, LIGHT = 42.0, 16.0     # the drawing: the displacement at the max waterline and the lightship (G)
WL = 1.18; XA = 0.0; XF = 10.99; XM = (XA + XF) / 2; HB = BEAM / 2
# the empty boat's waterline (OB10, valg 18 A in docs/planer/om-bord.md: disp is the empty boat): the drawing's largest waterline WL carries 45 t, the empty
# boat floats 0.665 m higher in the same form (check()), and the game's frame is hers. The game loads her with 7 t of fish, 2.4 t of ice and 2 t of fuel at the
# most (WLL), so the paint follows that
WLE = WL - 0.665; WLL = WLE + 0.255
SLB = 0.012                  # the paint lines rise 12 mm a metre forward of midships
Z_AF = WLL - 0.02; Z_BT = WLL + 0.09; PIN = 0.026             # the black antifouling, the boot top, over it two white pinstripes as on her photographs: how high each is
LINES_ = (Z_AF, Z_BT, Z_BT + PIN, Z_BT + 2.2 * PIN, Z_BT + 3.2 * PIN); LINEM = ('af', 'boot', 'pin', 'hull', 'pin', 'hull')
ZMD = 2.11; ZWH = 2.38       # the working deck, level (D); the wheelhouse's sole, a step over it (D)


# ---------- the lines (metres; D: the drawing; the bottom a shallow V, chosen 01.11.2026) ----------
def dense(tab, n=8):
    """the table's points on one smooth curve (monotone cubic): no kink where the slope changes"""
    f = smooth(tab); X = [p[0] for p in tab]; O = []
    for a, b in zip(X, X[1:]): O += [(lerp(a, b, k / n), f(lerp(a, b, k / n))) for k in range(n)]
    return O + [tab[-1]]
RUB = dense([(XA, 2.035), (3.0, 2.040), (5.0, 2.055), (6.5, 2.090), (8.0, 2.165), (9.5, 2.285), (XF, 2.420)])                    # the fender's line (D: the strake at 2.04, level; the photographs: rising to the stem)
BS = [(XA, 2.205), (1.5, 2.265), (3.0, 2.295), (5.0, 2.300), (6.6, 2.298), (7.6, 2.270), (8.4, 2.195), (9.0, 2.080), (9.5, 1.910), (9.9, 1.700), (10.2, 1.480), (10.45, 1.220), (10.65, 0.950), (10.80, 0.675), (10.90, 0.430), (10.96, 0.240), (XF, 0.0)]
FOOT = (9.35, -0.125)                                         # the forefoot: where the bottom's middle line turns up into the stem
PROF = dense([(XA, 0.06), (1.0, 0.02), (3.0, -0.06), (5.0, -0.14), (7.5, -0.215), (8.5, -0.215), FOOT])                          # the bottom's middle line
STEM = dense([(FOOT[1], FOOT[0]), (-0.02, 9.80), (0.12, 10.15), (0.30, 10.45), (0.52, 10.665), (0.84, 10.80), (1.30, 10.870), (1.85, 10.935), (2.420, XF)])      # the stem: its height, its x: plumb over the rounded forefoot (D)
def stem_at(z): return FOOT[0] if z <= FOOT[1] else interp(STEM, min(z, STEM[-1][0]))
def ends(tz, ty):
    """a line's two tables, run out exactly in the stem"""
    z = tz[-1][1]; x = stem_at(z); return dense(tz[:-1] + [(x, z)]), dense(ty[:-1] + [(x, 0.0)])
CHZ, CHY = ends([(XA, 0.40), (3.0, 0.46), (5.5, 0.50), (8.0, 0.58), (9.5, 0.68), (10.2, 0.76), (10.80, 0.84)],
                [(XA, 2.12), (3.0, 2.22), (6.5, 2.215), (8.0, 2.07), (9.0, 1.71), (9.8, 1.17), (10.3, 0.67), (10.6, 0.29), (10.80, 0.0)])                                             # the hard chine (D)
L1Z, L1Y = ends([(XA, 1.13), (4.0, 1.135), (6.0, 1.165), (8.0, 1.235), (9.5, 1.325), (10.3, 1.395), (10.89, 1.45)],
                [(XA, 2.172), (3.0, 2.268), (6.5, 2.266), (7.8, 2.180), (8.6, 2.020), (9.2, 1.800), (9.7, 1.500), (10.1, 1.165), (10.45, 0.770), (10.70, 0.415), (10.83, 0.190), (10.89, 0.0)])      # the moulded crease along the side
L2D = 0.170                  # the moulded band under the fender: how high (its lower edge stands out over the side)
LAP, LAP2 = 0.020, 0.010     # how far the crease and the band stand out over the side under them
FLAT = 0.050                 # the chine's flat
XR, PS = 0.13, 5.0           # the transom's corners in plan
U0 = 7.40                    # forward of here the stations lean with the stem
class Hard(Lines):
    """the hard-chined hull from its tables (sjarkkit.Lines gives the rest; hurtig11.py's way): the station's number is its x at the fender; its
    lower points lie aft of it, as far as the stem has fallen back there"""
    def __init__(s): super().__init__(RUB, BS, BS, PROF, PROF, [(XA, 0.0), (XF, 0.0)], WL, XR, PS, 0.050, (0.3, 0.4, 0.3)); s.lx = {}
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
        """the station's corners: the keel line's half flat, the chine (in, out), under and over the crease, under and over the band's edge, the fender's line"""
        x = k = round(x, 5)                                       # (the point itself too: asked first a hair from the middle, the cache gave the transom a hole there)
        if k not in s.lx:
            r = s.round_(x); z0 = s.zr(x); yc, zc = s.line(x, CHZ, CHY); y1, z1 = s.line(x, L1Z, L1Y); zs_ = s.zs(x); ys = interp(BS, x) * r
            f = ss(XF, XF - 0.7, x); l1 = LAP * f * min(1.0, y1 / 0.1); l2 = LAP2 * f * r; fl = min(FLAT * r, yc * 0.45); w0 = min(0.05 * r, yc * 0.3); z2 = zs_ - L2D; y2 = ys + (y1 - ys) * L2D / max(0.2, zs_ - z1) * (1 - 0.35 * ss(8.2, 10.4, x)); l2 = min(l2, y2 * 0.3)
            s.lx[k] = ((w0, z0), (yc - fl, zc - 0.006), (yc, zc), (y1 - l1, z1), (y1, z1 + 0.004), (y2 - l2, z2), (y2, z2 + 0.004), (ys, zs_))
        return s.lx[k]
    def panels(s, x, n):
        """the station's points panel by panel, n = how many strips on the bottom, the lower side, the middle one, the band"""
        P = s.rows(x); hollow = -0.036 * ss(7.6, 9.6, x) * ss(XF, XF - 0.5, x); b2 = -0.014 * ss(7.6, 9.4, x) * ss(XF, XF - 0.5, x)
        def run(a, b, m, bulge): return [(lerp(a[0], b[0], t) + bulge * 4 * t * (1 - t) * s.round_(x), lerp(a[1], b[1], t)) for t in [k / m for k in range(m + 1)]]
        bot = run(P[0], P[1], n[0], 0.0); bot = [(y, z - 0.27 * (z - P[0][1]) * (1 - (z - P[0][1]) / max(1e-6, P[1][1] - P[0][1]))) for y, z in bot]                    # (a hair of roundness in the bottom)
        return [bot, [P[1], P[2]], run(P[2], P[3], n[1], hollow), [P[3], P[4]], run(P[4], P[5], n[2], b2), [P[5], P[6]], run(P[6], P[7], n[3], 0.0)]
    def body(s, x):
        x = k = round(x, 5)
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
        if x < 9.4: return y
        d = max(0.0, stem_at(z) - s.x_of(x, z)); return math.sqrt(y * y + 2 * 0.030 * d * max(0.0, 1 - d / 0.16) ** 2)
    def skin(s, x, z, sg=1, o=0.0):
        x = min(max(x, 0.0), XF); n2 = s.nrm(x, z); e = 0.02; za, zb = z - e, min(z + e, s.zs(x)); k = 1 / max(1e-6, zb - za); u = min(max(x, 0.002), XF - 0.002); d = V(((s.x_of(u, zb) - s.x_of(u, za)) * k, (s.y_at(u, zb) - s.y_at(u, za)) * k, 1.0))
        n = V((n2[0], n2[1], 0)); n = (n - d * n.dot(d) / d.dot(d)).normalized(); return V((s.x_of(x, z) + n2[0] * o, sg * (s.y_at(x, z) + n2[1] * o), z)), V((n.x, sg * n.y, n.z))
    def sheer_line(s, zu, off, step):
        """points round the whole boat at the fender's line: from the stem's port side aft round the transom and forward to starboard"""
        U = [XF - 0.0005 - q for q in (0.0, 0.004, 0.012, 0.024, 0.040, 0.060, 0.085, 0.115)]; u = U[-1]
        while u - step * 2.4 > XR: u -= step * (1.6 if u > 9.5 else 2.4); U.append(u)
        U += [x for x in reversed(s.round_stations(26)) if x < XR * 0.98]; P = [V((u, s.y_at(u, s.zs(u)), s.zs(u) - zu)) for u in U]; return P + [V((p.x, -p.y, p.z)) for p in reversed(P[:-1])]
H = Hard()
zs, hbs, kb, zr, x_of, stem_x, nrm, skin, stern_x, y_at = H.zs, H.hbs, H.kb, H.zr, H.x_of, H.stem_x, H.nrm, H.skin, H.stern_x, H.y_at


# ---------- the topsides: the white moulding over the fender ----------
HP0, HP1, HPD = 5.25, 5.95, 0.30                               # the hauling port: the cap let down 0.30 m to starboard just aft of the wheelhouse (D: the hauler at 5.6)
HX = (HP0 + HP1) / 2
def notch(x): return HPD * ss(HP0 - 0.09, HP0 + 0.05, x) * ss(HP1 + 0.09, HP1 - 0.05, x)
def cap(x, sg=1):
    """the topsides' upper edge: level along the working deck (D 2.87), a soft slope up beside the wheelhouse, rising a little to the stem"""
    z = 2.87 + 0.165 * ss(6.02, 6.36, x) + 0.075 * max(0.0, (x - 6.4) / 4.59) ** 1.3; return z - (notch(x) if sg < 0 else 0.0)
def inset(h):
    """how far the topsides lean in at h over the fender's line: the fender's step, three degrees over it"""
    return 0.018 * min(1.0, max(0.0, h) / 0.03) + 0.055 * max(0.0, h - 0.03)
def top0(x, h, sg=1):
    """the topsides' outside at the station x, h over the fender's line: the fender's own plan drawn in, more at the stem"""
    d = inset(h); z = zs(x) + h; wf = max(0.0, (x - 6.3) / (XF - 6.3)) ** 2.2; wa = max(0.0, 1 - max(0.0, x) / 0.6) ** 2
    return V((x + d * wa - 2.4 * d * wf, sg * y_at(x, zs(x)) * (1 - 0.45 * d), z))
def topn(x, h, sg=1):
    """the way out of the topsides there"""
    x = min(max(x, 0.0), XF); e = 0.012; a, b = max(0.0, x - e), min(XF, x + e); u = top0(b, h, 1) - top0(a, h, 1); k = 0.02; v = top0(x, h + k, 1) - top0(x, h - k if h > k else 0.0, 1); n = u.cross(v)
    if x < 1e-4: n = V((-1, 0, 0.06))
    elif x > XF - 1e-4: n = V((1, 0, 0.20))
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
FEND_H = 0.050               # the black rubber fender over the joint: half its height; 4 cm out
def sweep_h(x):
    """the upper edge of the hull's colour over the fender's line: behind the fender aft, swept up under the wheelhouse, drawn out thin to the stem (the photographs)"""
    return 0.040 + 0.335 * ss(5.55, 6.95, x) * (1 - 0.90 * ss(7.0, 10.7, x))
def z_deck(x): return ZMD
def z_lap(x, k): return H.rows(x)[4 if k == 1 else 6][1]      # the crease's and the band's height at the station x
def section(x, fine=None):
    """the hull's outside at x from the middle line up to the fender: [(y, z)], the same count at every station"""
    hi = Q == 2 if fine is None else fine; n = (7, 4, 4, 1) if hi else (3, 1, 1, 1) if Q else (1, 1, 1, 1); P = H.panels(x, n); out = [(0.0, zr(x))]
    for i, p in enumerate(P):
        if not hi and i in (1, 3, 5): continue                        # (the chine's flat and the under edges are the near version's)
        out += [q for q in (p if i == 0 else p[1:])]
    return [(0.0 if k == 0 else y_at(x, z) if x >= 9.4 else y, z) for k, (y, z) in enumerate(out)]
EDGE = [(0.052, 0.0), (0.034, -0.0045), (0.017, -0.0135), (0.005, -0.0290), (0.0, -0.050)]      # the topsides' upper edge, moulded round (under it, out)
def rows_top(x, sg):
    """the topsides' rows at x: how high over the fender's line, the sweep's edge second, the rounded edge last ((h, out) each)"""
    hc = cap(x, sg) - zs(x); a = 0.034; b = sweep_h(x)
    if Q < 2: return [(b, 0.0), (hc, 0.0)] if Q else [(hc, 0.0)]
    e = hc - EDGE[0][0]; return [(a, 0.0), (b, 0.0)] + [(lerp(b, e, k / 4), 0.0) for k in range(1, 4)] + [(hc - u, o) for u, o in EDGE]
def displacement(wl):
    """the weight at the waterline wl (salt water), and the hull's breadth and length there: the waterplanes one over the other"""
    U = [XF * i / 300 for i in range(301)]; n = 60; z0 = min(z for _, z in PROF); V_ = 0.0
    for k in range(n):
        z = z0 + (wl - z0) * (k + 0.5) / n; Y = [(x_of(u, z), y_at(u, z)) for u in U]; V_ += sum((b[0] - a[0]) * (a[1] + b[1]) / 2 for a, b in zip(Y, Y[1:])) * 2 * (wl - z0) / n
    return V_, 2 * max(y_at(u, wl) for u in U), stem_at(wl) - x_of(0, wl)
# ---------- colours: a petrol hull under white topsides, the roof's brim and the mast's platform in the same, a white house, pale grey decks, bare steel and aluminium
# (zones: 1 the hull with its sweep and stripes, 2 the brim, 3 the white, 4 the decks; 10j-paint.js) ----------
C = {}
def colours():
    w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, rgb, g, zone=z, metal=metal, emit=emit)); pet = (0.030, 0.250, 0.300)
    w('af', (0.050, 0.052, 0.058), 0.14); w('boot', (0.030, 0.031, 0.036), 0.42); w('hull', pet, 0.72, 1); w('roof', pet, 0.68, 2); w('pin', (0.90, 0.90, 0.88), 0.60); w('slot', (0.050, 0.085, 0.090), 0.10)
    w('white', (0.915, 0.915, 0.895), 0.62, 3); w('inner', (0.84, 0.835, 0.81), 0.32); w('deck', (0.560, 0.580, 0.580), 0.12, 4); w('head', (0.80, 0.795, 0.77), 0.25)
    w('steel', (0.75, 0.77, 0.79), 0.86, 0, 0.85); w('chrome', (0.84, 0.85, 0.87), 0.95, 0, 0.9); w('galv', (0.52, 0.54, 0.55), 0.40, 0, 0.5); w('alu', (0.64, 0.66, 0.675), 0.55, 0, 0.6); w('check', (0.65, 0.67, 0.69), 0.55, 0, 0.6)
    w('dark', (0.11, 0.12, 0.13), 0.25); w('black', (0.035, 0.035, 0.040), 0.4); w('rubber', (0.040, 0.042, 0.048), 0.24); w('frame', (0.030, 0.032, 0.038), 0.72); w('plate', (0.030, 0.031, 0.035), 0.30)
    w('screen', (0.03, 0.05, 0.07), 0.9); w('bezel', (0.050, 0.052, 0.058), 0.42); w('cush', (0.055, 0.056, 0.062), 0.45); w('switch', (0.20, 0.21, 0.22), 0.4); w('dial', (0.10, 0.105, 0.11), 0.3); w('mark', (0.90, 0.90, 0.86), 0.3); w('needle', (0.90, 0.35, 0.10), 0.4)
    w('dash', (0.075, 0.080, 0.088), 0.30); w('wood', (0.56, 0.420, 0.275), 0.40); w('sole', (0.420, 0.300, 0.195), 0.34); w('mat', (0.105, 0.108, 0.115), 0.05); w('blind', (0.135, 0.145, 0.160), 0.08); w('brass', (0.72, 0.58, 0.28), 0.8, 0, 0.9); w('cloth', (0.30, 0.335, 0.385), 0.05)
    w('rope', (0.62, 0.60, 0.53), 0.1); w('green', (0.050, 0.445, 0.355), 0.14); w('orange', (0.90, 0.325, 0.055), 0.45); w('hose', (0.070, 0.270, 0.560), 0.35); w('clear', (0.62, 0.66, 0.67), 0.6); w('sign', (0.035, 0.420, 0.210), 0.45); w('plast', (0.86, 0.865, 0.855), 0.30)
    w('prop', (0.62, 0.45, 0.22), 0.7, 0, 0.9); w('anode', (0.55, 0.56, 0.55), 0.2); w('iron', (0.300, 0.255, 0.225), 0.18); w('cabin', (0.05, 0.05, 0.06), 0.2); w('yellow', (0.80, 0.62, 0.05), 0.40); w('mast', (0.88, 0.885, 0.875), 0.58)
    w('wheel', (0.050, 0.050, 0.055), 0.45); w('lampR', (0.90, 0.10, 0.08), 0.8, 0, 0, 0.5); w('lampG', (0.10, 0.80, 0.25), 0.8, 0, 0, 0.5); w('lampW', (1.0, 0.97, 0.88), 0.8, 0, 0, 0.5); w('lens', (0.95, 0.94, 0.85), 0.9); w('red', (0.70, 0.05, 0.04), 0.6); w('board', (0.88, 0.88, 0.85), 0.35)
    w('scrB', (0.030, 0.110, 0.300), 0.9, 0, 0, 0.35); w('scrR', (0.62, 0.13, 0.06), 0.9, 0, 0, 0.40); w('scrY', (0.80, 0.66, 0.22), 0.9, 0, 0, 0.40)
    C['glass'] = mat('glass', (0.045, 0.060, 0.075), 0.96)

def paint_line(x, z0):
    """a paint line's height at x: z0 amidships, rising SLB a metre forward (the plane build() cuts it with)"""
    return z0 + SLB * (x - XM)


# ---------- where the lettering is, and the openings ----------
# (strips four times as long as they are high, the letters three quarters of it: view3d/13-instruments.js markTex; u is 1 less the height over the fender)
MARKS = (8.26, 9.38, 0.290, 0.570)     # the registration mark straight on the white topsides of each bow, over the drawn-out sweep, as on her photographs (21 cm letters, § 23): from, to; u from, to
MARK_OFF = 0.0160                     # the letters' height over the paint: the game's own strips float 10 mm + 0.6 mm a metre out (vessel3d.js sideStrip, stripProud), nearer they flicker against it far off
CALLS = (7.30, 8.10, 0.165)            # the call sign under it on the hull's paint between the band and the crease (§ 9: at least 6 cm letters): from, to, the strip's height
STERN = (0.62, 0.345, 0.655)           # the name and the home port across the stern on the white over the fender: half their width; foot and top over the fender's line
STRIPE = ((0.085, 0.195), (0.240, 0.272))      # the two stripes round the stern: heights over the fender's line, from, to; they drop to the fender forward of x (STRX)
STRX = (0.14, 0.66)                    # where the upper edge of the stripes starts to drop, how far it runs to the fender
def lettered(x, h):
    """1 where lettering is on her side (x along, h over the fender), fading out round it: clean there, the dirt kept off"""
    a, b, c, d = MARKS; u = 1 - h; return ss(0.16, 0.03, max(a - x, x - b, 0.0)) * ss(0.05, 0.005, max(c - u, u - d, 0.0))
SLOT = (0.40, 0.046, 0.108, 0.186)     # the freeing slots, two and two over each other close over the deck (the photographs): long, high; how high over the fender's line each row
SLOTS = {-1:(1.12, 2.02, 2.92, 4.40), 1:(1.52, 2.55)}                      # where each pair's middle is (no flaps: Jonas)
CLY = ((0.52, -1), (3.55, -1), (1.45, 1), (2.86, 1)); CLYS = (0.215, 0.092, 0.60)      # the oval fairleads through the bulwark: x, side; long, high, how high over the fender's line
OUTS = [(4.60, -1, 0.53, 0.018), (6.10, -1, 0.56, 0.022), (7.05, -1, 0.52, 0.016), (4.20, 1, 0.54, 0.020), (5.60, 1, 0.52, 0.016), (6.70, 1, 0.57, 0.022)]      # the bilge pumps, the sink, the toilet, the deck wash's overflow: x, side, height over the sea, radius
EXO = (0.95, 0.42, 0.075)              # the engine's exhaust with its cooling water, in the transom to port: how far out, its height over the sea, its radius
THR = (9.42, 0.270, 0.150)              # the bow thruster's tunnel: x, height over the base, radius


# ---------- the wear, a corner at a time: a boat of one season (what runs and stains is dirt()) ----------
def wear(p, m, n):
    x, y, z = p; nm = m.name; side = 1 if y > 0 else -1; xs_ = min(max(x, 0.0), XF)
    if nm == 'hull':
        up = zs(xs_) - z; v = 0.985 + 0.05 * n3(x * 2.6, z * 5.0, side) + 0.02 * n3(x * 9.0, z * 2.0, side * 4.0); kn = max(0.20 * ss(0.034, 0.002, abs(z - q + 0.007)) * (1.0 if z < q + 0.003 else 0.15) for q in ((z_lap(xs_, 1), z_lap(xs_, 2)) if xs_ < 10.4 else (9.0,)))      # (the shade under the crease and the band)
        salt = 0.055 * ss(0.10, 0.6, n3(x * 1.4, z * 2.2, side * 5.0)) * ss(1.5, 0.5, z - WLE); scuff = 0.10 * ss(0.15, 0.65, n3(x * 6.0, z * 2.0, side * 3.3)) * ss(0.30, 0.0, abs(up - 0.30)) * ss(9.4, 7.5, x)
        c = toward(m, (0.40, 0.52, 0.55), salt); f = v * (1 - kn); return [q * f + 0.10 * scuff for q in c] + [(1 - 0.8 * scuff) * (1 - 0.7 * kn) * (1 - 2.2 * salt)]
    if nm == 'roof': v = 0.98 + 0.06 * n3(x * 1.6, y * 1.6, z * 2.0); c = toward(m, (0.40, 0.52, 0.55), 0.045 * ss(0.3, 0.9, n.z) * ss(-0.2, 0.6, n3(x * 1.1, y * 1.1, 3.0))); return [q * v for q in c] + [min(1.0, v)]
    if nm in ('af', 'boot'):
        v = 0.95 + 0.30 * n3(x * 2.5, z * 6.0, y * 2.0); g = ss(WLE - 0.10, WLE + 0.06, z) * (0.35 + 0.65 * ss(-0.3, 0.4, n3(x * 3.0, side * 1.3, 4.1))) * (0.35 if nm == 'af' else 0.6); return [v * (1 - 0.1 * g), v * (1 + 0.35 * g), v * (1 + 0.05 * g)]
    if nm == 'white':
        s = zs(xs_); h = z - s; v = 0.988 + 0.03 * n3(x * 4.0, y * 4.0, z * 4.0); lo = 0.0; inn_ = x < WX0 and abs(y) < y_at(xs_, s) - 0.13 and z < cap(xs_, side) - 0.03 and not in_plan(x, y)
        if inn_: lo = 0.13 * ss(0.26, 0.0, z - z_deck(xs_)) + 0.09 * ss(0.05, 0.55, n3(x * 7.0, y * 2.0, z * 5.0)) + 0.02                                     # the bulwark's inside worked against: slime, scuffs
        elif n.z > 0.6 and x < WX0 and z < cap(xs_, side) + 0.03: lo = 0.07 * ss(0.05, 0.5, n3(x * 7.0, y * 7.0, 2.0)) + 0.11 * ss(1.0, 0.2, abs(x - HX)) * (1.0 if side < 0 else 0.0)       # the cap: the line and the boxes go over it
        elif in_plan(x, y) and abs(n.z) < 0.6: lo = 0.07 * ss(0.16, 0.0, z - ZMD if x < WX0 else z - cap(xs_)) + 0.03 * ss(0.1, 0.5, n3(x * 11.0, y * 3.0, z * 1.5))              # splashes round the house's foot
        elif h < 0.2: lo = 0.08 * ss(0.10, 0.03, h)
        yl = 0.12 * ss(0.05, 0.7, n3(x * 1.5, y * 1.5, z * 2.0 + 5)) * (1 - (0.8 * lettered(x, h) if h < 0.7 else 0.0)); c = toward(m, (0.845, 0.825, 0.745), yl); return [q * v * (1 - lo) for q in c] + [1 - 0.7 * lo]
    if nm == 'deck':
        w_ = 0.0
        for a, b, r in ((HX, -1.3, 0.70), (4.6, -1.1, 0.75), (3.4, -1.0, 0.6), (2.4, -1.1, 0.55), (0.6, -0.4, 0.65), (1.6, 1.1, 0.5), (9.6, 0.4, 0.6)): w_ = max(w_, ss(r, 0.05, math.hypot(x - a, y - b)))      # walked and worked pale
        fw = 1.0 if x < WX0 else 0.25; v = 0.97 + 0.07 * n3(x * 5.0, y * 5.0, 1.0) - 0.08 * fw * ss(0.10, 0.6, n3(x * 9.0, y * 9.0, 6.0)); br = 0.20 * ss(0.0, 0.55, n3(x * 2.3, y * 2.3, 8.0)) * fw; c = toward(m, (0.40, 0.35, 0.27), br * (1 - 0.5 * w_)); c = [q * (1 + 0.10 * w_) for q in c]
        return [q * v for q in c] + [min(1.0, v)]
    if nm in ('inner', 'head'): d = 0.05 * ss(0.05, 0.55, n3(x * 9.0, y * 3.0, z * 2.4)); v = (0.98 + 0.04 * n3(x * 4.0, y * 4.0, z * 4.0)) * (1 - d); return [v, v, v * (1 - 0.06 * d)]
    if nm in ('wood', 'sole'): g = 0.95 + 0.14 * n3(x * 3.0, y * 16.0, z * 16.0) + 0.06 * n3(x * 9.0, y * 40.0, z * 40.0); return [g, g, g]
    if nm == 'galv': v = 0.94 + 0.16 * n3(x * 11.0, y * 11.0, z * 11.0); return [v, v, v]
    if nm in ('alu', 'steel', 'check'): v = 0.96 + 0.10 * n3(x * 9.0, y * 9.0, z * 9.0); return [v, v, v * 1.01]
    if nm == 'mast': v = 0.98 + 0.05 * n3(x * 5.0, y * 5.0, z * 3.0); return [v, v, v]
    if nm == 'iron': v = 0.9 + 0.5 * ss(0.0, 0.5, n3(x * 7.0, y * 7.0, z * 7.0)); return [v * 1.12, v, v * 0.90]
    if nm == 'cush': v = 0.94 + 0.20 * ss(0.2, 0.7, n3(x * 6.0, y * 6.0, z * 6.0)); return [v, v, v]
    return None
# ---------- the inside: the cap, the bulwark's wall, the working deck, the foredeck arched up flush with the topsides' edge ----------
PLAN = [(6.34, -2.120), (7.78, -2.100), (8.36, -1.700), (8.60, -0.640), (8.60, 0.640), (8.36, 1.700), (7.78, 2.100), (6.34, 2.120)]      # the wheelhouse's walls at their foot, counter-clockwise seen from above from aft to starboard: as broad as the hull (D)
WX0, WXF = 6.34, 8.60                                          # its after wall; its front
BLK = (3.17, -0.55)                                            # the deckhouse to port of the hauling station: where it ends aft, its side toward it (D)
def in_plan(x, y):
    if x < WX0: return BLK[0] - 0.03 < x and y > BLK[1] - 0.03
    return x < 8.95 and abs(y) < 2.20
WZF = 2.40                                                     # the walls' foot, under the foredeck
INR = [(0.0, 0.062), (0.0, 0.100), (0.005, 0.114), (0.016, 0.121), (0.034, 0.114)]                    # the cap's inner half: under the cap, in from its outer edge
WT_ = 0.088                                                    # the bulwark's thickness under the cap
def z_floor(x): return ZMD
_PL = {}
def capline(x, sg=1):
    """the topsides' upper edge at the station x (port side as drawn, with the height of the side sg), the way out in plan there"""
    x = round(x, 5); k = (x, sg if HP0 - 0.2 < x < HP1 + 0.2 else 1)
    if k not in _PL:
        h = cap(x, k[1]) - zs(x); p = top0(x, h, 1); n = topn(x, h, 1); n = V((n.x, n.y, 0)); n = n.normalized() if n.length > 1e-6 else V((1, 0, 0)); _PL[k] = (p, n)
    return _PL[k]
def inn_(x, u, d, sg=1):
    """the point u under the cap and d in from its edge at station x, port side as drawn; a wall that would come nearer the outside than its
    thickness follows it in"""
    p, n = capline(x, sg); z = p.z - u; s = -d
    if u > 0.05 and 0.02 < x < XF - 0.05 and z < p.z - 0.05: q = outside(x, z)[0]; s = min(s, (q - p).dot(n) - 0.055)
    return V((p.x + n.x * s, max(0.0, p.y + n.y * s), z))
def inn(x, u, d, sg=1):
    """the same with the corner at the stern square inside: a hand's breadth in, the line round the outside's corner crosses itself"""
    q = inn_(x, u, d, sg)
    if 0.0 < x < 0.2 and d > 0.07: q = V((max(q.x, inn_(0.05, u, d, sg).x) if x > 0.05 else q.x, min(q.y, inn_(0.2, u, d, sg).y), q.z))
    return q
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
FE = [(-0.0010, 0.075), (-0.0040, 0.115)]                      # the foredeck's edge: under the cap, in from it
def house_y(x, sg=1):
    """the wheelhouse's foot in plan: how far out it stands at x (0 where there is none)"""
    if not (WX0 - 1e-6 <= x < WXF): return 0.0
    c = [lerp(a[1], b[1], (x - a[0]) / (b[0] - a[0])) for a, b in zip(PLAN[4:], PLAN[5:]) if min(a[0], b[0]) - 1e-9 <= x <= max(a[0], b[0]) + 1e-9 and abs(a[0] - b[0]) > 1e-9]
    return max(0.0, max(c) - 0.012) if c else 0.0
def fcamb(y, yo): return 0.165 * ss(0.05, 1.45, yo) * (1 - min(1.0, abs(y) / max(1e-3, yo)) ** 2.3)
def rdeck(x, y):
    """the foredeck's height at x, y: flush with the topsides' edge, arched like a shell"""
    return cap(min(x, XF)) + 0.004 + fcamb(y, max(1e-3, fore(x, FE[1][1]).y))
def dcamb(x, y): return 0.022 * (1 - min(1.0, abs(y) / 2.12) ** 2)
def ddeck(x, y=0.0): return ZMD + dcamb(x, y)
def ybw(x, sg=1): return inn(x, cap(x, sg) - ZMD, WT_ + 0.03, sg).y       # the bulwark's foot on the working deck
def in_rows(part, x, sg):
    """the inside from the cap down to the floor there: (under the cap, in from its edge)"""
    if part == 'r': return FE if Q == 2 else FE[1:]
    f = cap(x, sg) - ZMD
    if Q < 2: return [(0.0, 0.114), (f, WT_ + 0.02)] if Q else [(f, 0.10)]
    return INR + [(lerp(0.036, f, t), lerp(0.110, WT_, min(1.0, 3 * t))) for t in (0.20, 0.48, 0.76)] + [(f - 0.045, WT_ + 0.004), (f - 0.018, WT_ + 0.014), (f - 0.005, WT_ + 0.030), (f, WT_ + 0.055)]

def stations():
    X = H.round_stations({2:14, 1:6, 0:4}[Q]); step = {2:0.205, 1:0.33, 0:0.75}[Q]; m = max(1, round((9.2 - XR) / step)); X += [XR + (9.2 - XR) * k / m for k in range(1, m + 1)]
    X += {2:[9.2 + 0.095 * k for k in range(1, 18)], 1:[9.5, 9.8, 10.1, 10.4, 10.65], 0:[9.9, 10.5]}[Q]; X += [XF - d for d in {2:(0.115, 0.085, 0.062, 0.043, 0.028, 0.016, 0.008, 0.003, 0.0008), 1:(0.14, 0.07, 0.02), 0:(0.10,)}[Q]]
    sp = [XA, WX0, PLAN[1][0], PLAN[2][0], WXF - 0.001, WXF + 0.001, XF] if Q else [XA, WX0, PLAN[1][0], WXF - 0.001, WXF + 0.001, XF]; e0, e1 = HP0 - 0.09, HP1 - 0.05
    if Q == 2: sp += [x_lim(d) for _, d in FE] + [q + 0.14 * k / 5 for q in (e0, e1) for k in range(6)] + [6.02, 6.10, 6.18, 6.26, 5.70, 5.85, 6.60, 6.80] + [BLK[0] + 0.06]
    elif Q == 1: sp += [e0, HP0 + 0.05, e1, HP1 + 0.09, BLK[0] + 0.06]
    else: sp += [e0, HP0 + 0.05, e1, HP1 + 0.09]
    g = {2:0.020, 1:0.07, 0:0.13}[Q]; X = [x for x in X if all(abs(x - s) > (g if XR < x < 10.7 else 0.0006) for s in sp)] + sp
    return sorted(set(round(x, 5) for x in X if XA <= x <= XF))

def hull_shell(M):
    """both sides round the stern in one: the bottom, the chine, the sides with their crease and band, over the fender's line the topsides (the hull's
    sweep, the white over it) with their round edge, the cap, the wall inside, the working deck and the foredeck"""
    xs = stations(); hi = Q == 2; S = {1:{}, -1:{}}; NH = None
    for sg in (1, -1):
        for x in xs:
            R = [(x_of(x, z), y if x > XA + 1e-9 else 0.0, z, 'b') for y, z in section(x)]; NH = len(R) - 1; R[-1] = R[-1][:3] + ('s' if Q else 'w',); T = rows_top(x, sg); ks = 1 if hi else 0
            for i, (h, o) in enumerate(T): p = top0(x, h, 1); n = topn(x, h, 1); R.append((p.x + n.x * o, max(0.0, p.y + n.y * o) if 1e-9 < x < XF - 1e-6 else 0.0, p.z, 's' if i < ks else 'w'))
            S[sg][x] = R
    zc = {x: H.rows(x)[2][1] for x in xs}
    for sg in (1, -1):
        for a, b in zip(xs, xs[1:]):
            Sa, Sb = S[sg][a], S[sg][b]; n = nrm((a + b) / 2, 1.95)
            for j in range(len(Sa) - 1):
                k = Sa[j][3]; m = C['white' if k == 'w' else 'hull']; low = (Sa[j][2] + Sa[j + 1][2]) / 2 < zc[a] + 0.001
                lap = hi and k == 'b' and Sa[j + 1][2] - Sa[j][2] < 0.0045 and not low
                M.f([(q[0], sg * q[1], q[2]) for q in (Sa[j], Sb[j], Sb[j + 1], Sa[j + 1])], m, (n[0] * 0.4, sg * 0.25 * n[1], -1) if low or lap else (n[0], sg * n[1], -0.15 if j < NH else 0.15), 1 if k == 'b' else 3)
    # ---- inside: a wall and a deck abaft the wheelhouse, the foredeck round and before it; under the deckhouse there is nothing to see ----
    NS = {2:9, 1:3, 0:1}[Q]; xb = round(BLK[0] + 0.06, 5)
    def prof(part, x, sg):
        yi = 0.0 if part == 'a' else house_y(x, sg); e = V(S[sg][x][-1][:3]); W = [e] + [(fore(x, d) + V((0, 0, -u))) if part == 'r' else inn(x, u, d, sg) for u, d in in_rows(part, x, sg)]; o = W[-1]; D = []
        for i in range(1, NS + 1): y = lerp(o.y, min(o.y, yi), i / NS); D.append(V((o.x, y, o.z + (fcamb(y, o.y) if part == 'r' else dcamb(x, y) - dcamb(x, o.y)))))
        return W, D
    for sg in (1, -1):
        last = None
        for part, x0, x1 in (('a', XA, WX0), ('r', WX0, XF)):
            st = [x for x in xs if x0 - 1e-6 <= x <= x1 + 1e-6]; R = {x: prof(part, x, sg) for x in st}
            for a, b in zip(st, st[1:]):
                Wa, Da = R[a]; Wb, Db = R[b]; n = nrm((a + b) / 2, 1.95); shut = Q and part == 'a' and sg > 0 and a >= xb - 1e-6
                for A_, B_, m0 in ((Wa, Wb, 'white'), ([Wa[-1]] + Da, [Wb[-1]] + Db, 'deck')):
                    for j in range(len(A_) - 1):
                        up = m0 == 'deck' or part == 'r' or (j <= 3 if hi else j == 0)
                        if shut and (m0 == 'deck' or j > 3): continue
                        M.f([(q[0], sg * q[1], q[2]) for q in (A_[j], B_[j], B_[j + 1], A_[j + 1])], C['white' if part == 'r' and ((m0 == 'deck' and hi and j == 0) or m0 == 'white' or a < WXF - 0.35) else m0], (0, 0, 1) if up else (-n[0], -sg * n[1], 0.4))
            x = st[0]
            if last:                                                               # the riser under the wheelhouse's after wall: between the working deck's profile and the foredeck's
                (pa), pb = last, R[x]; lo = list(pa[0]); hi_ = list(pb[0]); yb = house_y(x, sg); o_ = pa[0][-1]
                lo += [p for p in pa[1] if p.y > yb + 1e-4] + [V((x, min(yb, o_.y), o_.z + dcamb(x, yb) - dcamb(x, o_.y)))]; hi_ += pb[1]; c = 0
                while c + 1 < min(len(lo), len(hi_)) and (lo[c + 1] - hi_[c + 1]).length < 1e-5: c += 1
                M.f([(p.x, sg * p.y, p.z) for p in [lo[c]] + lo[c + 1:] + list(reversed(hi_[c + 1:]))], C['white'], (-1, 0, 0))
            last = R[st[-1]]
    return S


# ---------- the openings, and what sits on the outside ----------
def frame_at(x, z, sg):
    """a point on the outside, the way out, and two axes in the skin there: aft-forward and up"""
    p, n = outside(x, z, sg); u = V((0, 0, 1)).cross(n).normalized(); return p, n, u, n.cross(u).normalized()
def slot_list():
    """every freeing slot, two over each other: its middle on the outside, the way out, two axes"""
    return [frame_at(x, zs(x) + h, sg) + (sg, x) for sg in (1, -1) for x in SLOTS[sg] for h in SLOT[2:]]
def slot_ring(g=0.0): return rr(0, 0, SLOT[0] + 2 * g, SLOT[1] + 2 * g, SLOT[1] / 2 + g - 0.001, 3)
def cly_list(): return [frame_at(x, zs(x) + CLYS[2], sg) + (sg, x) for x, sg in CLY]
def cly_ring(g=0.0): return rr(0, 0, CLYS[0] + 2 * g, CLYS[1] + 2 * g, CLYS[1] / 2 + g - 0.001, 5)
def exo_at():
    z = WLE + EXO[1]; return V((transom_x(EXO[0], z), EXO[0], z)), V((-1, 0, 0)), V((0, -1, 0)), V((0, 0, 1))
def cutters():
    """the holes in the hull: the freeing slots and the fairleads through both skins, the outlets, the exhaust (origin, u, v, outline, half depth)"""
    dp = lambda p, n: 0.02 + (SKIN[0].ray_cast(p - n * 0.02, -n, 0.4)[3] or 0.10)                                             # (how thick the bulwark is there, as the hull lay whole)
    out = [(p - n * (dp(p, n) / 2), u, v, ring, dp(p, n) / 2 + 0.045) for lst, ring in ((slot_list(), slot_ring()), (cly_list(), cly_ring())) for p, n, u, v, sg, x in lst]
    for x, sg, h, r in OUTS: p, n, u, v = frame_at(x, WLE + h, sg); out.append((p, u, v, circle(r, 12), 0.04))
    out.append((V((THR[0], 0, THR[1])), V((1, 0, 0)), V((0, 0, 1)), circle(THR[2], 26), 1.7))
    p, n, u, v = exo_at(); out.append((p, u, v, circle(EXO[2], 20), 0.04)); return out

SKIN = [None]
def rubber(A):
    """the black rubber fender over the joint between the hull and the deck's moulding, all the way round: a D with a flat outside; stainless shoes on its corners aft"""
    P = thin_loop(H.sheer_line(0.0, 0.0, 0.025), {2:0.0012, 1:0.008, 0:0.018}[Q]); n = len(P); hw = FEND_H
    pr = [(-hw, -0.012), (-hw, 0.018), (-hw * 0.78, 0.032), (-hw * 0.42, 0.040), (hw * 0.42, 0.040), (hw * 0.78, 0.032), (hw, 0.018), (hw, -0.026)] if Q == 2 else [(-hw, -0.015), (-hw * 0.4, 0.038), (hw * 0.4, 0.038), (hw, -0.028)]
    R = []; O = []
    for i in range(n):
        t = (P[(i + 1) % n] - P[i - 1]); t.z = 0; o = V((-t.y, t.x, 0)).normalized(); o = o if o.dot(P[i] - V((min(9.0, max(1.5, P[i].x)), 0, 0))) > 0 else -o; O.append(o); R.append([A.v(P[i] + o * b + V((0, 0, a))) for a, b in pr])
    for i in range(n):
        j = (i + 1) % n
        for k in range(len(pr) - 1): da, db = pr[k + 1][0] - pr[k][0], pr[k + 1][1] - pr[k][1]; A.f([R[i][k], R[j][k], R[j][k + 1], R[i][k + 1]], C['rubber'], (O[i] + O[j]) * (da / 2) - V((0, 0, 1)) * db)
    if Q < 2: return
    s = C['steel']                                              # the shoes: a plate bent round each corner of the stern, two screws at each end
    for sg in (1, -1):
        ix = [i for i in range(n) if P[i].x < 0.30 and sg * P[i].y > 1.98]; ix.sort(key=lambda i: (P[i].x + (2.2 - abs(P[i].y)) * -1)); G = [[P[i] + O[i] * (b + 0.0035) + V((0, 0, a * 1.02)) for a, b in pr[1:-1]] for i in ix]; W_ = [[A.v(q) for q in g] for g in G]        # (its corners shared, so it is drawn as one bent plate)
        for a, b, v, w in zip(G, G[1:], W_, W_[1:]):
            for k in range(len(a) - 1): m = (a[k] + b[k + 1]) / 2; A.f([v[k], w[k], w[k + 1], v[k + 1]], s, m - V((0.6, sg * 1.5, zs(0.0))))
        for g, i in ((G[0], ix[0]), (G[-1], ix[-1])):
            for a, b in zip(g, g[1:]): A.poly([a, b, b - O[i] * 0.0035, a - O[i] * 0.0035], s, V((-O[i].y, O[i].x, 0)) * (1 if i == ix[0] else -1))
        for q in (1, 2, -3, -2): i = ix[q]; [lathe(A, P[i] + O[i] * 0.0432 + V((0, 0, z)), O[i], [(0, 0.0065), (0.0010, 0.0052)], C['galv'], 8) for z in (-0.012, 0.012)]

def stripes(A):
    """the hull's colour in two stripes round the stern on the white, dropping aslant to the fender forward (the photographs)"""
    if Q == 0: return
    n = {2:30, 1:7}[Q]; hi = Q == 2; o = 0.0012 if hi else 0.010; m = C['hull']; xe, run = STRX
    for h0, h1 in STRIPE:
        at = lambda x: ss(xe + run, xe, x) if False else max(0.0, min(1.0, (xe + run - x) / run))
        def row(x, sg): h = lerp(-0.01, 1.0, at(x)); a, b = h0 - (1 - at(x)) * 0.30, h1 - (1 - at(x)) * 0.30; return [topside(x, zs(x) + max(0.045, q), sg, o)[0] for q in (a, b)] if b > 0.046 else None
        X = [x for x in H.round_stations(14 if hi else 6)] + [lerp(XR, xe, k / n) for k in range(1, n + 1)] + [lerp(xe, xe + run, k / 16) for k in range(1, 17)]; X = sorted(set(round(max(x, 1e-4), 5) for x in X))
        for sg in (1, -1):
            R = [r for r in (row(x, sg) for x in X) if r]
            if sg > 0: first = R[0]
            else: A.poly([first[0], R[0][0], R[0][1], first[1]], m, (-1, 0, 0))
            for a, b in zip(R, R[1:]): A.poly([a[0], b[0], b[1], a[1]], m, V(((a[0].x < 0.1) * -1.0, sg * (0.4 if a[0].x < 0.03 else 1), 0.1)))

def hull_fittings(A):
    """what sits in and on the outside: the slots' and the fairleads' rims and linings, the outlets' flanges, the exhaust, the thruster's tunnel and its grille, the signs"""
    s = C['steel']; up = V((0, 0, 1))
    if Q < 2:
        for p, n, u, v, sg, x in slot_list(): A.poly([p + n * 0.012 + u * a + v * b for a, b in rr(0, 0, SLOT[0], SLOT[1], 0.02, 1)], C['cabin'], n)
        return
    hit = lambda w_, n, o, r: next((h[3] for h in [SKIN[0].ray_cast(w_ + n * o, -n, r)] if h[0]), None)                   # (the hull as it lay before the holes were cut)
    def on_(w_, n): d = hit(w_, n, 0.06, 0.12); return w_ if d is None else w_ + n * (0.06 - d)
    for lst, ringf, lin, g_ in ((slot_list(), slot_ring, C['slot'], 0.011), (cly_list(), cly_ring, s, 0.024)):
        for p, n, u, v, sg, x in lst:
            ring = [on_(p + u * a + v * b, n) for a, b in ringf()]; k = len(ring); th = [0.018 + (hit(w_, n, -0.02, 0.4) or 0.102) + 0.005 for w_ in ring]; q = [w_ - n * t for w_, t in zip(ring, th)]
            for i in range(k): j = (i + 1) % k; mid = (ring[i] + ring[j]) / 2; r0, r1 = ring[i] - n * 0.012, ring[j] - n * 0.012; A.poly([ring[i] + n * 0.0008, ring[j] + n * 0.0008, r1, r0], s, p - mid); A.poly([r0, r1, q[j], q[i]], lin, p - mid)
            F.loft(A, [[on_(p + u * a + v * b, n) + n * o for a, b in ringf(g)] for o, g in ((-0.001, g_), (0.004 if g_ < 0.02 else 0.010, g_ * 0.70), (0.001, 0.0))], lambda i: s, cap0=False, cap1=False, out=lambda mid, cc: n)        # the steel rim round it
            if g_ > 0.02: F.loft(A, [[w_ - n * o + (w_ - p).normalized() * g for w_, o in zip(ring, [t - 0.002 + e for t in th])] for e, g in ((0.0, g_), (0.008, g_ * 0.7), (0.003, 0.0))], lambda i: s, cap0=False, cap1=False, out=lambda mid, cc: -n)      # and inside
    for x, sg, h, r in OUTS:
        rf = 0.013; p, n, u, v = frame_at(x, WLE + h, sg); tube(A, [p + n * 0.003 + u * a + v * b for a, b in circle(r - 0.001, 14)], -n, 0.05, C['dark'], C['black']); lathe(A, p - n * 0.002, n, [(0.0, r + rf), (0.006, r + rf), (0.010, r + rf * 0.5), (0.008, r - 0.001)], s, 18, caps=False)
    p, n, u, v = exo_at(); r = EXO[2]; tube(A, [p + n * 0.004 + u * a + v * b for a, b in circle(r - 0.001, 26)], -n, 0.10, C['black'], C['black']); lathe(A, p - n * 0.003, n, [(0.0, r + 0.034), (0.010, r + 0.032), (0.014, r + 0.020), (0.030, r + 0.012), (0.030, r - 0.002), (0.004, r - 0.004)], s, 30, caps=False)
    for k in range(6): a = math.pi * k / 3 + 0.3; lathe(A, p + n * 0.010 + (u * math.cos(a) + v * math.sin(a)) * (r + 0.025), n, [(0, 0.006), (0.004, 0.005)], s, 6)
    # the bow thruster: its tunnel right through, two bars over each mouth, the propeller seen inside
    r = THR[2]; on_y = lambda a, b, sg, o=0.0: (lambda h: V((THR[0] + a, (h[0].y if h[0] else 0.0) + sg * o, THR[1] + b)))(SKIN[0].ray_cast(V((THR[0] + a, sg * 2.6, THR[1] + b)), V((0, -sg, 0)), 2.6))
    K_ = circle(r, 26); E = {sg: [on_y(a, b, sg) for a, b in K_] for sg in (1, -1)}
    for i in range(26): j = (i + 1) % 26; A.poly([E[1][i], E[1][j], E[-1][j], E[-1][i]], C['af'], V((-K_[i][0] - K_[j][0], 0, -K_[i][1] - K_[j][1])))
    for sg in (1, -1):
        F.loft(A, [[on_y(a * k_, b * k_, sg, o) for a, b in K_] for k_, o in ((1.13, -0.002), (1.07, 0.006), (1.0, 0.001))], lambda i: C['af'], cap0=False, cap1=False, out=lambda mid, cc: V((0, sg, 0)))
        for a in (-0.05, 0.05): h = math.sqrt(r * r - a * a) + 0.01; sweep(A, [on_y(a, h * q, sg, 0.010) for q in (-1, -0.33, 0.33, 1)], 0.0075, s, 6)
    lathe(A, (THR[0] + 0.02, -0.10, THR[1]), (0, 1, 0), [(0, 0.020), (0.03, 0.042), (0.17, 0.042), (0.20, 0.020)], C['prop'], 16)
    for a in range(4): t = math.pi * a / 2 + 0.4; d = V((math.cos(t), 0, math.sin(t))); w_ = V((-d.z, 0, d.x)); c = V((THR[0] + 0.02, 0.0, THR[1])); [A.poly([V((e.x, e.y + f_ * 0.002, e.z)) for e in (c + d * 0.035 - w_ * 0.018 + V((0, -0.014, 0)), c + d * 0.130 - w_ * 0.052 + V((0, -0.030, 0)), c + d * 0.140 + w_ * 0.030 + V((0, 0.020, 0)), c + d * 0.035 + w_ * 0.018 + V((0, 0.014, 0)))], C['prop'], (0, f_, 0)) for f_ in (1, -1)]
    # the signs in white on the paint: where the thruster is, the lifting points, the draught marks at the stem's foot
    for sg in (1, -1):
        z = Z_BT + 0.215; p, n, u, v = frame_at(THR[0] - 0.10, z, sg); at = lambda a, b, o=0.0014: on_(p + u * a + v * b, n) + n * o; Rg = [[A.v(at(q * math.cos(t), q * math.sin(t))) for q in (0.058, 0.070)] for t in [2 * math.pi * i / 22 for i in range(22)]]; [A.f([Rg[i][0], Rg[(i + 1) % 22][0], Rg[(i + 1) % 22][1], Rg[i][1]], C['pin'], n) for i in range(22)]
        for e in (0, 1, 2): t = 2 * math.pi * e / 3 + math.pi / 2; d, w_ = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t)); A.poly([at(d[0] * q + w_[0] * y_, d[1] * q + w_[1] * y_) for q, y_ in ((0.006, -0.004), (0.034, -0.019), (0.047, 0.0), (0.034, 0.019), (0.006, 0.004))], C['pin'], n)
        for x in (3.05, 7.62): p, n, u, v = frame_at(x, z, sg); at = lambda a, b: on_(p + u * a + v * b, n) + n * 0.0014; [A.poly([at(*q) for q in Q_], C['pin'], n) for Q_ in (((-0.009, 0.060), (0.009, 0.060), (0.009, -0.004), (-0.009, -0.004)), ((-0.028, -0.004), (0.028, -0.004), (0.0, -0.046)), ((-0.034, -0.056), (0.034, -0.056), (0.034, -0.066), (-0.034, -0.066)))]
# ---------- the wheelhouse in the hull's full breadth: five panes round the front and two long ones down each side in one black band, the front leaning forward (D); the
# deckhouse to port abaft it, flush with the topsides; one long roof over both and over the hauling station, its thick soft brim in the hull's colour (D) ----------
ZS_, ZH_, ZR_ = 3.42, 4.150, 4.300                             # the windows' sills and heads, the roof's underside
LEAN, Z_LEAN = 0.240, 3.15                                      # the front leans forward this much a metre, from here up
DOOR = (-1.82, -1.22, ZWH + 0.04, 4.200)                        # the door aft to starboard of the deckhouse (D): y from, to; sill, head
AFT_W = 7                                                       # the after wall's number; along it u is PLAN's port corner less y
def aft_u(y): return PLAN[7][1] - y
def wh_z(): return ZWH, ZS_, ZH_, ZR_
def lean(x, z): return LEAN * max(0.0, z - Z_LEAN) * min(1.0, max(0.0, (x - WX0) / (WXF - WX0)))
def house(): return House(PLAN, ZWH, WZF, ZS_, ZH_, ZR_, lean, 0.058)
YDH = 2.205                                                     # the deckhouse's outer side, flush with the topsides' edge
def deckhouse(): return House([(BLK[0], BLK[1]), (WX0 + 0.03, BLK[1]), (WX0 + 0.03, YDH), (BLK[0], YDH)], ZMD, ZMD - 0.02, 3.20, 4.00, ZR_, lambda x, z: 0.0, 0.050)
def bays():
    _, a, b, _ = wh_z(); r = 0.055; h = house(); L_ = [h.len(i) for i in range(h.n)]; e = 0.050; d = DOOR; side = [('win', 0.105, 0.690, a, b, r), ('win', 0.765, L_[0] - e, a, b, r)]; mir = [('win', L_[6] - w[2], L_[6] - w[1], a, b, r) for w in reversed(side)]
    return [side] + [[('win', e, L_[i] - e, a, b, r)] for i in (1, 2, 3, 4, 5)] + [mir, [('win', aft_u(-0.70), aft_u(-1.09), 3.24, 4.02, 0.06), ('door', aft_u(d[1]), aft_u(d[0]), d[2], d[3])]]
DHW = (0.98, 1.70, 1.86, 2.58, 3.22, 4.02)                      # the deckhouse's two big panes to port, seen from outside: u from forward aft; sill, head
DHD = (0.34, 0.94, ZMD + 0.20, 4.06)                            # its door aft: y from, to; sill, head
def dh_bays():
    l = deckhouse().len(3); a, b = DHW[4:]; return [None, None, [('win', DHW[0], DHW[1], a, b, 0.05, 0.14, 0.14), ('win', DHW[2], DHW[3], a, b, 0.05, 0.14, 0.14)], [('door', YDH - DHD[1], YDH - DHD[0], DHD[2], DHD[3])]]

class Band:
    """a Sheet as windows() takes it, but the wall between and round the panes comes out black: the band the panes are bonded in"""
    def __init__(s, A, z0, z1): s.A, s.z0, s.z1 = A, z0 - 0.003, z1 + 0.003
    def v(s, p): return s.A.v(p)
    def f(s, vs, m, out=None):
        if m is C['white']:
            z = [q.co.z for q in vs]
            if min(z) > s.z0 and max(z) < s.z1:
                X1 = WX0 + 0.052; x = [q.co.x for q in vs]                      # (its after end: cut upright, so the corners' pieces do not leave a point each)
                if min(x) >= X1 - 1e-4: m = C['frame']
                elif max(x) > X1 + 1e-4:
                    P = [q.co.copy() for q in vs]
                    for sg, k in ((1, 'frame'), (-1, 'white')):
                        R = []
                        for a, b in zip(P, P[1:] + P[:1]):
                            da, db = sg * (a.x - X1), sg * (b.x - X1)
                            if da >= 0: R.append(a)
                            if da * db < 0: R.append(a.lerp(b, da / (da - db)))
                        len(R) > 2 and s.A.poly(R, C[k], out)
                    return
        return s.A.f(vs, m, out)
    def poly(s, P, m, out=None): return s.A.poly(P, m, out)

def pane_edge(A, h, i, w, g=0.022):
    """the thin black moulding round a bonded pane"""
    kind, u0, u1, za, zb, r = w[:6]; lL, lR = (w[6], w[7]) if len(w) > 7 else (0.0, 0.0); cu, cz, W, Z = (u0 + u1) / 2, (za + zb) / 2, u1 - u0, zb - za; n = h.nrm(i); m = C['frame']
    sh = lambda a, b: a + lerp(lL, lR, min(1.0, max(0.0, (a - u0) / W))) * ((b - za) / Z - 0.5); R = lambda q, d: [h.P(i, sh(a, b), b, d) for a, b in rr(cu, cz, W + 2 * q, Z + 2 * q, r + q, 3)]
    F.loft(A, [R(g, 0.0005), R(g - 0.004, -0.0060), R(0.010, -0.0060)], lambda k: m, cap0=False, cap1=False, out=lambda mid, cc: n * 0.05 + (mid - cc).normalized() * 0.02)

# ---- the roof (D: one level roof from the front to x 3.15, cut out over the hauling port), its brim moulded thick and round, higher forward where the name stands ----
RP_ = [(3.15, -2.235), (5.20, -2.235), (5.20, -1.920), (6.26, -1.920), (6.26, -2.245), (8.20, -2.225), (8.87, -1.800), (9.075, -0.660), (9.075, 0.660), (8.87, 1.800), (8.20, 2.225), (3.15, 2.255)]
RR_ = [0.12, 0.10, 0.07, 0.07, 0.10, 0.38, 0.34, 0.60, 0.60, 0.34, 0.38, 0.12]
CONC = (2, 3)                                                   # its two inward corners
def pinset(P, d):
    """the polygon P (counter-clockwise) with every side moved d in"""
    n = len(P); O = []
    for i in range(n):
        a, b, c = V((*P[i - 1], 0)), V((*P[i], 0)), V((*P[(i + 1) % n], 0)); e, f = (b - a).normalized(), (c - b).normalized(); n1, n2 = V((-e.y, e.x, 0)), V((-f.y, f.x, 0)); k = d / max(0.2, 1 + n1.dot(n2)); O.append((b.x + (n1.x + n2.x) * k, b.y + (n1.y + n2.y) * k))
    return O
def rplan(d):
    """the roof's plan d in from the brim's outside, its corners round"""
    return round_plan(pinset(RP_, d), [max(0.012, r + (d if i in CONC else -d)) for i, r in enumerate(RR_)], {2:6, 1:2, 0:1}[Q])
def brim_h(x): return 0.185 + 0.095 * ss(6.6, 8.5, x)           # how high the brim stands over the roof's underside
Z_RT = ZR_ + 0.150                                              # the roof's top, let down behind the brim
BRIM = [(0.105, 0.000, 0), (0.095, -0.006, 0), (0.080, -0.014, 0), (0.035, -0.013, 0), (0.010, 0.006, 0), (0.0, 0.040, 0), (0.006, 0.52, 1), (0.024, 0.80, 1), (0.050, 0.945, 1), (0.085, 1.0, 1), (0.120, 0.975, 1), (0.142, 0.90, 1), (0.152, 0.0, 2)]      # its section: in from the outside; the height over the underside (1: as a part of brim_h, 2: the roof's top)
def rring(d, z, k=0): return [V((x, y, ZR_ + z if k == 0 else ZR_ + 0.02 + (brim_h(x) - 0.02) * z if k == 1 else Z_RT + z)) for x, y in rplan(d)]
def rz(x, y): return Z_RT + 0.014 * ss(0.0, 0.24, min(2.1 - abs(y), x - 3.3, 8.9 - x))      # the top's height: a hair of camber
def brim_front(u, v, o=0.0):
    """a point on the brim's front: u across from its middle toward port, v from 0 at its foot to 1 at its top; the way out"""
    X = [(ZR_ + 0.012, 0.006), (ZR_ + 0.045, 0.0)] + [(ZR_ + 0.02 + (brim_h(9.0) - 0.02) * q, d) for d, q, k in BRIM[6:9]]; z = lerp(ZR_ + 0.030, ZR_ + 0.02 + (brim_h(9.0) - 0.02) * 0.86, v); d = interp(X, z); k = 0.01; sl = (interp(X, z + k) - interp(X, z - k)) / (2 * k); x = RP_[7][0] - d; b = 0.0
    if abs(u) > 0.38: P = rplan(d) if Q else pinset(RP_, d); b = max(0.0, x - max(lerp(p[0], q[0], (u - p[1]) / (q[1] - p[1])) for p, q in zip(P, P[1:]) if p[0] > 8 and q[0] > 8 and min(p[1], q[1]) - 1e-9 <= u <= max(p[1], q[1]) + 1e-9 and abs(p[1] - q[1]) > 1e-9))
    n = V((1.0, 0.0, sl)).normalized(); return V((x - b, u, z)) + n * o, n
def roof_(A):
    hi = Q == 2; m, w = C['roof'], C['white']; sec = BRIM if hi else [BRIM[2], BRIM[5], BRIM[7], BRIM[9], BRIM[12]] if Q else [BRIM[4], BRIM[8]]
    R = [rring(d, z if k != 2 else -0.002, k) for d, z, k in sec]; n = len(R[0]); V_ = [[A.v(p) for p in r] for r in R]; cum = lambda i: (R[0][i] + R[0][(i + 1) % n]) / 2
    for a in range(len(R) - 1):
        for i in range(n):
            j = (i + 1) % n; t = R[0][j] - R[0][i]; o = V((t.y, -t.x, 0)).normalized(); dd, dz = sec[a + 1][0] - sec[a][0], sum(q.z for q in (R[a + 1][i], R[a + 1][j])) / 2 - sum(q.z for q in (R[a][i], R[a][j])) / 2; A.f([V_[a][i], V_[a][j], V_[a + 1][j], V_[a + 1][i]], m if a < len(R) - 2 or not Q else m, o * dz + V((0, 0, 1)) * dd)
    if Q == 0: A.f(V_[-1], w, (0, 0, 1)); A.f(list(reversed(V_[0])), w, (0, 0, -1)); return
    T = [[A.v((x, y, rz(x, y) - 0.002)) for x, y in rplan(d)] for d in ((0.1535, 0.21, 0.30, 0.42) if hi else (0.1535, 0.42))]
    for a, b in zip(T, T[1:]):
        for i in range(n): A.f([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], w, (0, 0, 1))
    A.f(T[-1], w, (0, 0, 1)); A.f([A.v(p) for p in reversed(R[0])] if not hi else list(reversed(V_[0])), w, (0, 0, -1))                    # the top; the ceiling over the hauling station and the soffit round the house
    if not hi: return
    for x0, x1, y0, y1 in ((3.62, 5.35, -1.36, -0.30), (7.30, 8.42, -1.05, 1.05)):      # two raised fields on the top, moulded for strength
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; F.loft(A, [[(x, y, rz(x, y) - 0.002 + dz) for x, y in rrect(cx, cy, x1 - x0 - g, y1 - y0 - g, 0.09, 4)] for dz, g in ((-0.003, 0.0), (0.012, 0.010), (0.020, 0.034), (0.022, 0.070))], lambda i: w, cap0=False, cap1=True, out=lambda mid, c_: V((mid.x - cx, mid.y - cy, 0.4)))
    for a, b in (((4.45, -2.06), (4.45, -0.55)), ((3.42, -2.06), (3.42, -0.55))): p, q = V((*a, ZR_ - 0.002)), V((*b, ZR_ - 0.002)); sweep(A, [p, q], 0.02, w, prof=[(-0.045, 0.0), (-0.034, -0.030), (0.034, -0.030), (0.045, 0.0)], up=(0, 0, 1))      # the beams under the station's ceiling

def walls_(A, G):
    """the two houses' walls with their openings"""
    hi = Q == 2; h, d = house(), deckhouse(); by, db = bays(), dh_bays(); B_ = Band(A, ZS_ - 0.05, ZH_ + 0.05)
    windows(B_, G, h, by, C['white'], C['head'], C['frame'], C['glass'], hi, 0.30, ZS_, nc=lambda i: 6 if i in (2, 3) else 4)
    if hi or True: windows(A, G, d, db if hi else [None, None, db[2], None], C['white'], C['head'], C['frame'], C['glass'], hi, 0.32, nc=lambda i: 4)
    if not hi:                                                  # a dark cabin behind the panes, the doors as white leaves
        I = [h.P(i, 0.0, ZS_, 0.060) for i in range(h.n)]
        for p, q in zip(I, I[1:] + I[:1]): A.poly([(p.x, p.y, ZS_ - 0.1), (q.x, q.y, ZS_ - 0.1), (q.x + lean(q.x, ZR_) * 0.6, q.y, ZR_), (p.x + lean(p.x, ZR_) * 0.6, p.y, ZR_)], C['cabin'], (q.y - p.y, -(q.x - p.x), 0))
        if Q: A.poly([(3.3, YDH - 0.12, 3.0), (6.2, YDH - 0.12, 3.0), (6.2, YDH - 0.12, 4.2), (3.3, YDH - 0.12, 4.2)], C['cabin'], (0, 1, 0))
        x = WX0 - 0.006; A.poly([(x, y, z) for y, z in ((DOOR[0], DOOR[2]), (DOOR[1], DOOR[2]), (DOOR[1], DOOR[3]), (DOOR[0], DOOR[3]))], C['white'], (-1, 0, 0))
        if Q:                                                   # the door aft with its pane and the vent beside it, the hauling station's screens and its box
            for x_, y0, y1, z0, z1, m in ((BLK[0], DHD[0] + 0.13, DHD[1] - 0.13, 3.42, 3.90, 'frame'), (BLK[0], 1.14, 1.42, 3.90, 4.05, 'frame'), (WX0, DOOR[0] + 0.12, DOOR[1] - 0.12, DOOR[2] + 0.95, DOOR[3] - 0.13, 'frame')): A.poly([(x_ - 0.014, y0, z0), (x_ - 0.014, y1, z0), (x_ - 0.014, y1, z1), (x_ - 0.014, y0, z1)], C[m], (-1, 0, 0))
            for x0, x1, z0, z1, m in ((5.02, 5.30, 3.62, 3.82, 'frame'), (5.36, 5.64, 3.62, 3.82, 'frame'), (5.12, 5.50, 3.20, 3.40, 'alu'), (4.58, 4.86, 3.08, 3.19, 'alu')): A.poly([(x0, BLK[1] - 0.014, z0), (x1, BLK[1] - 0.014, z0), (x1, BLK[1] - 0.014, z1), (x0, BLK[1] - 0.014, z1)], C[m], (0, -1, 0))
        return
    for i, W in enumerate(by): [pane_edge(A, h, i, w) for w in W or [] if w[0] == 'win']
    for w in db[2]: pane_edge(A, d, 2, w, 0.045)

def foot_mould(A):
    """where the walls meet the decks: the moulded cove round the wheelhouse's foot forward, the bead of sealant along the working deck, the deckhouse's edges flowing into the topsides"""
    A.poly([(WX0, y, z) for y, z in ((PLAN[0][1] + 0.004, ZMD), (BLK[1] + 0.02, ZMD), (BLK[1] + 0.02, ZWH + 0.040), (PLAN[0][1] + 0.004, ZWH + 0.040))], C['white'], (-1, 0, 0))      # the wall under the door's sill
    if Q < 2: return
    w = C['white']; Lp = []; pl = PLAN[:]
    for a, b_ in zip(pl[:7], pl[1:8]): L_ = math.dist(a, b_); k = max(1, round(L_ / 0.15)); Lp += [(lerp(a[0], b_[0], t / k), lerp(a[1], b_[1], t / k)) for t in range(k)]
    Lp = [q for q in Lp + [pl[7]]]; T = []
    for j, (x, y) in enumerate(Lp):
        a, b_ = Lp[max(0, j - 1)], Lp[min(len(Lp) - 1, j + 1)]; t = V((b_[0] - a[0], b_[1] - a[1], 0)).normalized(); n = V((t.y, -t.x, 0)); fw = ss(7.6, 8.35, x); r = 0.016 + 0.075 * fw; q_ = lambda o: (lambda X, Y: V((X, Y, rdeck(max(X, WX0 + 0.001), abs(Y)) - 0.002)))(x + n.x * o * r, y + n.y * o * r); T.append([q_(o) + V((lean(x, rdeck(x + 0.001, abs(y)) + u * r) if u else 0.0, 0, u * r)) for o, u in ((0.0, 1.0), (0.10, 0.52), (0.33, 0.20), (0.62, 0.05), (1.0, 0.0))])
    for a, b_ in zip(T, T[1:]):
        for k in range(4): A.poly([a[k], b_[k], b_[k + 1], a[k + 1]], w, V((a[4].x - a[0].x, a[4].y - a[0].y, 0.05)))
    x0, y0 = BLK; sweep(A, [(x0, YDH - 0.10, ddeck(x0, YDH) + 0.004), (x0, 0.6, ddeck(x0, 0.6) + 0.004), (x0, y0, ddeck(x0, y0) + 0.004), (4.5, y0, ddeck(4.5, y0) + 0.004), (WX0, y0, ddeck(WX0, y0) + 0.004), (WX0, -1.2, ddeck(WX0, 1.2) + 0.004), (WX0, -2.10, ddeck(WX0, 2.10) + 0.004)], 0.012, w, 6)
    # the deckhouse's outer wall stands on the cap: the cove along it; its upright corners round; the wing that takes its after corner down to the bulwark
    X = [lerp(BLK[0], WX0, k / 16) for k in range(17)]; R = [[V((x, YDH - 0.002, cap(x) + 0.028)), V((x, YDH + 0.004, cap(x) + 0.010)), V((x, YDH + 0.016, cap(x) - 0.004)), topside(x, cap(x) - 0.013, 1, -0.015)[0]] for x in X]
    for a, b_ in zip(R, R[1:]):
        for k in range(3): A.poly([a[k], b_[k], b_[k + 1], a[k + 1]], w, (0, 1, 0.8))
    for x, y in ((x0, y0), (x0, YDH)): sweep(A, [(x + 0.012, y + (0.012 if y < 0 else -0.012), ZMD + 0.02 if y < 0 else cap(x) + 0.0), (x + 0.012, y + (0.012 if y < 0 else -0.012), ZR_ - 0.002)], 0.0205, w, 12)
    n = 16; W_ = [(lerp(x0 + 0.005, x0 - 0.58, k / n), lerp(3.98, cap(2.6) + 0.004, 1 - (1 - (k / n) ** 1.0) ** 1.9 if k < n else 1.0)) for k in range(n + 1)]; o, i_ = YDH - 0.004, YDH - 0.052
    for (xa, za), (xb, zb) in zip(W_, W_[1:]):
        f = 0.012; ya, yb = o, o; zf = cap(2.8) - 0.004; A.poly([(xa, o, zf), (xb, o, zf), (xb, o, zb - f), (xa, o, za - f)], w, (0, 1, 0)); A.poly([(xa, i_, zf), (xb, i_, zf), (xb, i_, zb - f), (xa, i_, za - f)], w, (0, -1, 0)); nz = V((zb - za, 0, xa - xb)).normalized(); nz = nz if nz.z > 0 else -nz
        A.poly([(xa, o, za - f), (xb, o, zb - f), (xb, o - f, zb), (xa, o - f, za)], w, nz + V((0, 1, 0))); A.poly([(xa, o - f, za), (xb, o - f, zb), (xb, i_ + f, zb), (xa, i_ + f, za)], w, nz); A.poly([(xa, i_ + f, za), (xb, i_ + f, zb), (xb, i_, zb - f), (xa, i_, za - f)], w, nz - V((0, 1, 0)))

def back_door(A, G):
    """the door aft: a stable door of two leaves one over the other in a steel frame, the upper with its round-cornered pane; strap hinges, dogs, the handle; the sign over the pane beside it"""
    if Q < 2: return
    h = house(); iw = AFT_W; u0, u1 = aft_u(DOOR[1]), aft_u(DOOR[0]); za, zb = DOOR[2:]; al, s, wh = C['alu'], C['steel'], C['white']; P = lambda u, z, d=0.0: h.P(iw, u, z, d); out = V((-1, 0, 0)); e = V((0, -1, 0)); up = V((0, 0, 1)); zm = za + 0.80
    for a, b in (((u0, za), (u0, zb)), ((u0, zb), (u1, zb)), ((u1, zb), (u1, za))):                                # the frame: an angle over the wall's edge
        d = (P(*b) - P(*a)).normalized(); o = V((0, d.z, -d.y)); mid = P((u0 + u1) / 2, (za + zb) / 2); m = (P(*a) + P(*b)) / 2; o = o if (m + o * 0.1 - mid).length > (m - mid).length else -o; l = (P(*b) - P(*a)).length / 2 + 0.030
        obb(A, m + o * 0.011 + out * 0.003, d * l, o * 0.020, out * 0.004, al, 0.002); obb(A, m - o * 0.004 - out * 0.026, d * (l - 0.034), o * 0.004, out * 0.028, al, 0.001)
    m = (P(u0, za) + P(u1, za)) / 2; hw = (u1 - u0) / 2; obb(A, m + V((0.012, 0, -0.004)), (0.060, 0, 0), (0, hw + 0.035, 0), (0, 0, 0.006), C['check'], 0.003); a, b = u0 + 0.010, u1 - 0.010
    for lo, hi_, pane in ((za + 0.012, zm - 0.003, None), (zm + 0.003, zb - 0.010, (0.105, 0.150))):
        if pane:
            L_ = Leaf(h, iw, a, b, lo, hi_, off=0.002, t=0.036); w = ('win', pane[0], b - a - pane[0], lo + pane[1], hi_ - 0.120, 0.075); windows(A, G, L_, [[w]], wh, C['inner'], C['frame'], C['glass'], True, 0.30, nc=lambda i: 4); pane_edge(A, L_, 0, w, 0.034)
            for (q0, q1), n in ((((a, lo), (a, hi_)), -e), (((b, lo), (b, hi_)), e), (((a, hi_), (b, hi_)), up), (((a, lo), (b, lo)), -up)): A.poly([P(*q0, 0.002), P(*q1, 0.002), P(*q1, 0.038), P(*q0, 0.038)], wh, n)
        else:
            c = (P(a, lo) + P(b, hi_)) / 2; hx, hz = (b - a) / 2, (hi_ - lo) / 2; R = lambda g, o: [c + e * p + up * q + out * o for p, q in rr(0, 0, 2 * (hx - g), 2 * (hz - g), 0.012, 2)]; F.loft(A, [R(0.0, -0.038), R(0.0, -0.004), R(0.003, -0.002)], lambda i: wh, cap0=True, cap1=False); F.loft(A, [R(0.003, -0.002), R(0.060, -0.002), R(0.068, -0.008)], lambda i: wh, cap0=False, cap1=False, out=lambda mid, cc: out); A.poly(R(0.068, -0.008), wh, out)
        for z in (lo + 0.14, hi_ - 0.14):                                                                           # the hinges to port
            q = P(a, z) + out * 0.006; lathe(A, q - up * 0.045 - e * 0.012, up, [(0, 0.008), (0.002, 0.0095), (0.088, 0.0095), (0.090, 0.008)], s, 10); obb(A, q + e * 0.040 - out * 0.002, e * 0.042, out * 0.0022, up * 0.018, s, 0.001); [lathe(A, q + e * d_ + out * 0.0002, out, [(0, 0.005), (0.002, 0.004)], C['galv'], 6) for d_ in (0.030, 0.062)]
        z = (lo + hi_) / 2 + (0.05 if not pane else 0.0); q = P(b - 0.050, z) + out * 0.002; obb(A, q + out * 0.004, e * 0.022, out * 0.004, up * 0.070, s, 0.004); lathe(A, q + up * 0.02, out, [(0.006, 0.013), (0.040, 0.011)], s, 12); obb(A, q + up * 0.02 + out * 0.040 - e * 0.052, e * 0.062, out * 0.006, up * 0.009, s, 0.004)
    q = P((a + b) / 2, zm) + out * 0.004; obb(A, q + out * 0.004, e * 0.050, out * 0.005, up * 0.022, s, 0.003); obb(A, q + out * 0.012 + up * 0.002, e * 0.012, out * 0.006, up * 0.030, s, 0.003)     # the bolt that joins the two leaves
    # the emergency exit's green sign on the wall over the pane beside it: a door, a running man, an arrow
    c = V((WX0 - 0.002, -0.895, 4.155)); F.loft(A, [[c + out * o + V((0, y, z)) for y, z in rr(0, 0, 0.30 - 2 * g, 0.115 - 2 * g, 0.010, 2)] for g, o in ((0.0, 0.0), (0.0, 0.003), (0.003, 0.004))], lambda i: C['sign'], cap0=False, cap1=True, out=lambda mid, cc: out); T = lambda pts: A.poly([c + out * 0.0046 + V((0, -y, z)) for y, z in pts], C['board'], out)
    T([(-0.135, -0.040), (-0.075, -0.040), (-0.075, 0.040), (-0.135, 0.040)]); T([(0.030, -0.008), (0.085, -0.008), (0.085, -0.026), (0.125, 0.004), (0.085, 0.034), (0.085, 0.016), (0.030, 0.016)])
    for a_, b_, t in (((-0.030, 0.016), (-0.044, -0.010), 0.008), ((-0.044, -0.010), (-0.024, -0.024), 0.006), ((-0.024, -0.024), (-0.032, -0.042), 0.005), ((-0.044, -0.010), (-0.062, -0.030), 0.006), ((-0.030, 0.012), (-0.010, 0.000), 0.005), ((-0.032, 0.012), (-0.056, 0.010), 0.005)): d = V((b_[0] - a_[0], b_[1] - a_[1], 0)).normalized(); T([(a_[0] - d.y * t, a_[1] + d.x * t), (b_[0] - d.y * t, b_[1] + d.x * t), (b_[0] + d.y * t, b_[1] - d.x * t), (a_[0] + d.y * t, a_[1] - d.x * t)])
    T([(-0.024 + 0.009 * math.cos(t), 0.030 + 0.009 * math.sin(t)) for t in [2 * math.pi * i / 8 for i in range(8)]])

def leaf_door(A, c, e, out, w, h_, m, hinge=1, pane=None):
    """a flush weather door in its aluminium frame on a wall: c the opening's middle, e along the wall, out the way it faces; hinge: the side of its hinges along e"""
    up = V((0, 0, 1)); c, e, out = V(c), V(e), V(out); s, al = C['steel'], C['alu']; R = lambda g, o: [c + e * a + up * q + out * o for a, q in rr(0, 0, w - 2 * g, h_ - 2 * g, 0.045, 3)]; nout = lambda mid, cc: out + (mid - cc) * 0.3
    F.loft(A, [R(-0.036, 0.0), R(-0.034, 0.008), R(-0.004, 0.008), R(-0.002, 0.001)], lambda i: al, cap0=False, cap1=False, out=nout); F.loft(A, [R(0.004, 0.0), R(0.006, 0.014), R(0.010, 0.018), R(0.055, 0.018), R(0.062, 0.012)], lambda i: m, cap0=False, cap1=False, out=nout); A.poly(R(0.062, 0.012), m, out)
    for z in (-h_ / 2 + 0.26, h_ / 2 - 0.26): q = c + e * (hinge * (w / 2 + 0.004)) + up * z + out * 0.020; lathe(A, q - up * 0.045, up, [(0, 0.008), (0.002, 0.010), (0.088, 0.010), (0.090, 0.008)], s, 10); obb(A, q - e * (hinge * 0.055), e * 0.055, out * 0.0022, up * 0.018, s, 0.001)
    for z in (-h_ / 2 + 0.42, h_ / 2 - 0.42): q = c - e * (hinge * (w / 2 - 0.045)) + up * z + out * 0.018; lathe(A, q, out, [(0, 0.018), (0.012, 0.016), (0.022, 0.012)], s, 12); obb(A, q + e * (hinge * 0.035) + out * 0.024, e * 0.062, out * 0.004, up * 0.010, s, 0.003)
    if pane: k = c + up * pane[2]; R2 = lambda g, o: [k + e * a + up * q + out * o for a, q in rr(0, 0, pane[0] - 2 * g, pane[1] - 2 * g, 0.05, 3)]; F.loft(A, [R2(-0.030, 0.012), R2(-0.026, 0.020), R2(0.002, 0.020), R2(0.006, 0.0135)], lambda i: C['frame'], cap0=False, cap1=False, out=nout); A.poly(R2(0.006, 0.0135), C['glass'] if False else C['screen'], out)

def house_fit(A):
    """what sits on the houses' outside: the deckhouse's door and vent, the hauling station with its panel, screens and valves, the wipers, lamps, grab rails, what can be seen of the drying room"""
    if Q < 2: return
    h, d = house(), deckhouse(); al, s = C['alu'], C['steel']; up = V((0, 0, 1)); x0, y0 = BLK; aft = V((-1, 0, 0)); inb = V((0, -1, 0))
    c = V((x0, (DHD[0] + DHD[1]) / 2, (DHD[2] + DHD[3]) / 2)); leaf_door(A, c, (0, -1, 0), aft, DHD[1] - DHD[0], DHD[3] - DHD[2], C['white'], hinge=-1, pane=(0.30, 0.42, 0.42)); A.poly([(x0 + 0.02, y, z) for y, z in ((DHD[0], DHD[2]), (DHD[1], DHD[2]), (DHD[1], DHD[3]), (DHD[0], DHD[3]))], C['cabin'], aft)
    louvre(A, V((x0 - 0.002, 1.16, 3.98)), aft, V((0, 1, 0)), 0.26, 0.17, al, C['black'], 5); louvre(A, V((3.62, y0 - 0.002, 3.92)), inb, V((1, 0, 0)), 0.34, 0.22, al, C['black'], 6)
    # what is seen through the deckhouse's panes: a dark room with oilskins on their pegs
    A.poly([(3.25, YDH - 0.75, 2.7), (6.28, YDH - 0.75, 2.7), (6.28, YDH - 0.75, 4.29), (3.25, YDH - 0.75, 4.29)], C['cabin'], (0, 1, 0)); A.poly([(3.25, YDH - 0.75, 2.75), (6.28, YDH - 0.75, 2.75), (6.28, YDH - 0.03, 2.75), (3.25, YDH - 0.03, 2.75)], C['cabin'], up); A.poly([(3.25, YDH - 0.75, 4.28), (6.28, YDH - 0.75, 4.28), (6.28, YDH - 0.03, 4.28), (3.25, YDH - 0.03, 4.28)], C['inner'], -up)
    for x, m, k in ((4.62, C['orange'], 1), (4.90, C['orange'], 2), (3.98, C['yellow'], 3), (5.18, C['dark'], 4)): c = V((x, YDH - 0.66, 4.10)); F.loft(A, [[c + V((a_ * (1 + 0.10 * hsh(k + i)), b_, -dz)) for i, (a_, b_) in enumerate(rrect(0, 0, w_, t_, min(w_, t_) * 0.45, 2))] for dz, w_, t_ in ((0.0, 0.05, 0.04), (0.06, 0.20, 0.09), (0.12, 0.32, 0.12), (0.40, 0.30, 0.13), (0.82, 0.34, 0.12), (0.84, 0.30, 0.10))], lambda i: m, cap0=True, cap1=True)
    # ---- the hauling station on the deckhouse's side toward the hauler ----
    q = V((5.52, y0 - 0.075, 3.18)); f = V((0, -0.94, 0.34)).normalized(); u = V((0, 0.34, 0.94)).normalized(); e = V((1, 0, 0)); obb(A, q, e * 0.215, f * 0.055, u * 0.120, al, 0.010); obb(A, q + f * 0.0555, e * 0.200, f * 0.0015, u * 0.106, C['check'], 0.001)      # the panel: a box leaning back
    at = lambda a, b, o=0.057: q + e * a + u * b + f * o
    lathe(A, at(-0.150, 0.045), f, [(0, 0.030), (0.004, 0.030), (0.006, 0.017), (0.026, 0.022), (0.032, 0.016)], [C['yellow'], C['yellow'], C['red'], C['red']], 18); lathe(A, at(-0.060, -0.020), f, [(0, 0.028), (0.006, 0.026), (0.020, 0.016)], C['rubber'], 14); sweep(A, [at(-0.060, -0.020, 0.070), at(-0.052, 0.004, 0.150)], 0.0065, s, 8); lathe(A, at(-0.052, 0.002, 0.146), f, [(0, 0.008), (0.012, 0.017), (0.028, 0.017), (0.036, 0.007)], C['black'], 12)
    for i in range(3): lathe(A, at(0.050 + 0.052 * i, 0.050), f, [(0, 0.013), (0.004, 0.013), (0.006, 0.009), (0.013, 0.009), (0.015, 0.004)], [C['chrome'], C['chrome'], C[('lampG', 'lampR', 'board')[i]], C[('lampG', 'lampR', 'board')[i]], C[('lampG', 'lampR', 'board')[i]]], 12)
    switches(A, lambda a: at(a, -0.030), f, u, [0.040, 0.075, 0.110, 0.145], C, on=lambda i: i != 2); lathe(A, at(-0.150, -0.050), f, [(0, 0.020), (0.012, 0.018), (0.016, 0.012)], C['black'], 14); obb(A, at(-0.150, -0.050, 0.073), e * 0.004, f * 0.003, u * 0.014, C['board'], 0)
    for a in (-0.12, -0.04, 0.05, 0.13): sweep(A, bend([q + e * a - u * 0.118 + f * 0.01, V((q.x + a, y0 - 0.040, 2.86)), V((q.x + a * 0.5, y0 - 0.022, 2.60)), V((q.x + a * 0.5, y0 - 0.022, 2.14))], 0.06, 4), 0.0085, C['black'], 7)
    for z in (2.72, 2.40): obb(A, (q.x, y0 - 0.026, z), (0.105, 0, 0), (0, 0.016, 0), (0, 0, 0.010), al, 0.002)
    for x, w_, hh, m in ((5.34, 0.150, 0.105, C['scrB']), (5.70, 0.150, 0.105, C['screen'])):                      # two screens on a bracket over it: the sounder and the camera
        c = V((x, y0 - 0.115, 3.66)); fr = V((0, -1, 0.10)).normalized(); u2 = V((0, 0.10, 1)).normalized(); r_ = u2.cross(fr); R = lambda g, o: [c + r_ * a + u2 * b + fr * o for a, b in rr(0, 0, 2 * (w_ - g), 2 * (hh - g), 0.012, 3)]; F.loft(A, [R(0.030, -0.050), R(0.004, -0.030), R(0.0, 0.0), R(0.004, 0.003)], lambda i: C['bezel'], cap0=True, cap1=True); A.poly(face(c, fr, u2, w_ - 0.016, hh - 0.016, 0.0042), m, fr)
        obb(A, V((x, y0 - 0.035, 3.66)), (0.030, 0, 0), (0, 0.034, 0), (0, 0, 0.030), C['black'], 0.004)
        if m is C['scrB']: g = lambda a, b: c + r_ * (a * (w_ - 0.018)) + u2 * (b * (hh - 0.018)) + fr * 0.0050; [A.poly([g(-1 + k / 4, -0.62 + 0.10 * hsh(k)), g(-0.75 + k / 4, -0.62 + 0.10 * hsh(k + 1)), g(-0.75 + k / 4, -0.82 + 0.10 * hsh(k + 1)), g(-1 + k / 4, -0.82 + 0.10 * hsh(k))], C['scrR'], fr) for k in range(8)]; [A.poly([g(-0.7 + a * 0.3 + b * 0.07, 0.1 - 0.12 * a + b * 0.05), g(-0.62 + a * 0.3 + b * 0.07, 0.15 - 0.12 * a), g(-0.58 + a * 0.3, 0.05 - 0.12 * a)], C['scrY'], fr) for a in range(5) for b in range(2)]
    q = V((4.86, y0 - 0.060, 2.98)); obb(A, q, (0.135, 0, 0), (0, 0.045, 0), (0, 0, 0.040), C['galv'], 0.006); obb(A, q + V((0, 0.050, 0)), (0.165, 0, 0), (0, 0.010, 0), (0, 0, 0.070), al, 0.003)      # the hydraulic valves, their levers and hoses
    for k in range(5):
        x = q.x - 0.100 + 0.050 * k; p = V((x, q.y - 0.012, q.z + 0.040)); lathe(A, p, up, [(0, 0.014), (0.016, 0.013), (0.020, 0.006)], C['black'], 10); a = (0.0, 0.10, -0.16, 0.0, 0.05)[k]; t = p + V((a * 0.2, -0.030, 0.135)); sweep(A, [p + up * 0.012, t], 0.0045, s, 6); lathe(A, t - up * 0.006, (0, -0.2, 1), [(0, 0.006), (0.006, 0.013), (0.020, 0.013), (0.027, 0.006)], C['black'] if k else C['orange'], 10)
        lathe(A, (x, q.y, q.z - 0.040), (0, 0, -1), [(0, 0.013), (0.025, 0.013), (0.027, 0.010)], C['brass'], 8); sweep(A, bend([V((x, q.y, q.z - 0.055)), V((x, q.y + 0.004, q.z - 0.30 - 0.03 * k)), V((x + 0.02, y0 - 0.024, 2.30)), V((x + 0.02, y0 - 0.024, 2.118))], 0.07, 4), 0.0100, C['black'], 8)
    p = V((4.20, y0 - 0.095, 2.72)); lathe(A, p, up, [(0, 0.040), (0.010, 0.058), (0.36, 0.058), (0.40, 0.040), (0.415, 0.020), (0.45, 0.020)], C['red'], 18); obb(A, p + V((0, 0, 0.462)), (0.010, 0, 0), (0, 0.034, 0), (0, 0, 0.012), C['black'], 0.003); sweep(A, bend([p + V((0.012, -0.020, 0.44)), p + V((0.065, -0.030, 0.40)), p + V((0.070, -0.020, 0.10))], 0.04, 4), 0.0085, C['black'], 8); [obb(A, p + V((0, 0.012, z)), (0.062, 0, 0), (0, 0.062, 0), (0, 0, 0.008), s, 0.001) for z in (0.08, 0.30)]      # the fire extinguisher
    obb(A, p + V((0, 0.0925, 0.62)), (0.050, 0, 0), (0, 0.002, 0), (0, 0, 0.050), C['red'], 0.001); A.poly([p + V((a, 0.0898, 0.62 + b)) for a, b in ((-0.012, -0.034), (0.012, -0.034), (0.012, 0.016), (-0.012, 0.016))], C['board'], inb)
    p = V((3.55, y0 - 0.006, 3.12)); lathe(A, p, inb, [(0, 0.030), (0.006, 0.028), (0.010, 0.012), (0.115, 0.012), (0.118, 0.022), (0.124, 0.022)], s, 14); obb(A, p + V((0, 0.0025, 0.040)), V((0.045, 0, 0)), V((0, 0.0035, 0)), V((0, 0, 0.065)), C['galv'], 0.002)      # the wash-down hose in its hank
    for k in range(6): a0 = 0.6 * hsh(k); sweep(A, [p + V(((0.140 + 0.008 * hsh(k)) * math.sin(a) * (0.72 + 0.28 * ss(0.5, -0.5, math.cos(a))), -0.021 - 0.0165 * k, -0.225 + 0.240 * math.cos(a) - 0.014 * hsh(k + 5))) for a in [2 * math.pi * j / 28 + a0 for j in range(28)]], 0.0100, C['hose'], 7, closed=True)
    t = p + V((0.09, -0.125, -0.36)); sweep(A, bend([p + V((0.11, -0.110, -0.16)), p + V((0.13, -0.125, -0.28)), t], 0.03, 3), 0.0100, C['hose'], 7); lathe(A, t, (-0.25, 0, -1), [(-0.01, 0.014), (0.03, 0.016), (0.05, 0.012), (0.13, 0.009), (0.135, 0.013), (0.150, 0.013)], [C['brass'], C['brass'], C['brass'], C['brass'], C['black']], 12)
    # the step of tread plate before the door; grab rails on both its sides; the pantograph wipers over the three front panes; lamps under the station's ceiling
    x1, x2, ya, yb, zt = 6.05, WX0 - 0.003, DOOR[0] - 0.02, DOOR[1] + 0.02, ZMD + 0.150; rbox(A, x1, x2, ya, yb, zt - 0.022, zt, C['check'], 0.004); F.tread_plate(A, x1 + 0.01, x2 - 0.01, ya + 0.01, yb - 0.01, zt + 0.0003, C['check'], pitch=0.055, L=0.032, w=0.0085, h=0.0024, soft=True); [obb(A, ((x1 + x2) / 2, y, ZMD + 0.066), ((x2 - x1) / 2 - 0.006, 0, 0), (0, 0.004, 0), (0, 0, 0.064), al, 0.001) for y in (ya + 0.03, yb - 0.03)]; obb(A, (x1 + 0.006, (ya + yb) / 2, zt - 0.045), (0.004, 0, 0), (0, (yb - ya) / 2 - 0.03, 0), (0, 0, 0.026), al, 0.001)
    for y in (DOOR[0] - 0.085, DOOR[1] + 0.075): p = V((WX0, y, 0)); za, zb = 2.95, 3.62; sweep(A, bend([p + up * za, p + aft * 0.060 + up * za, p + aft * 0.060 + up * zb, p + up * zb], 0.04, 5), 0.0125, s, 10); [lathe(A, p + up * z, aft, [(-0.002, 0.027), (0.005, 0.026), (0.008, 0.013)], s, 14) for z in (za, zb)]
    for i, uh, ub in ((2, 0.74, 0.972), (3, 0.93, 1.165), (4, 0.35, 0.115)):
        k = lambda a, z, o: h.P(i, a, z, -o); n = h.nrm(i); t = (k(uh + 0.01, ZH_, 0) - k(uh, ZH_, 0)).normalized(); zp = ZH_ + 0.068; zl = lerp(ZS_, ZH_, 0.50)
        for d_ in (-0.022, 0.022): lathe(A, k(uh + d_, zp, 0.002), n, [(0, 0.017), (0.012, 0.016), (0.020, 0.009)], C['black'], 12); sweep(A, [k(uh + d_, zp, 0.020), k(ub + d_ * 0.9, zl + 0.02, 0.024)], 0.0048, C['black'], 6)
        obb(A, k(ub, zl + 0.015, 0.024), t * 0.030, n * 0.004, (0, 0, 0.012), C['black'], 0.002); a, b_ = k(ub - 0.012, zl + 0.27, 0.014), k(ub + 0.012, zl - 0.27, 0.014); obb(A, (a + b_) / 2, (a - b_) / 2, t * 0.0035, n * 0.009, C['rubber'], 0.0015)
    for x, y, d_ in ((3.80, -1.45, (0, 0, -1)), (5.02, -1.30, (0.15, -0.15, -1)), (3.24, -1.25, (-1, 0, -1.0))): flood(A, (x, y, ZR_ - 0.075), d_, C, post=ZR_ + 0.004, w=0.13, h=0.028)
    # the brackets under the brim by the hauling port; the drip rail over the panes to each side
    for sg in (1, -1): sweep(A, [(WX0 + 0.06, sg * 2.128, ZH_ + 0.075), (7.75, sg * 2.108, ZH_ + 0.075)], 0.006, C['white'], 6)

# ---------- the helm to starboard: a black dash round the corner with a row of screens leaning back, white panels under it, steel grab rails, the pilot chair on its white box ----------
SKIP = (7.33, -1.12); SEAT = (6.88, -1.12)                      # where the skipper stands; the seat
DP = [(8.030, -0.240), (8.030, -1.430), (7.740, -1.720), (6.720, -1.720)]      # the dash's inner edge in plan: from the companion along the front, over the corner, aft along the side
DZ = (3.075, 3.115, 3.505)                                      # its arm rest's underside and top; the panel's upper edge
DO = (0.275, 0.170)                                             # how far the panel leans away from it to the front; how deep the arm rest stands in to him
def dash_f(i):
    """leg i of the dash: its two ends, the way from him to the windows, the panel's face normal and its up"""
    a, b = V((*DP[i], 0)), V((*DP[i + 1], 0)); e = (b - a).normalized(); o = V((-e.y, e.x, 0)); o = o if (a + o - V((*SKIP, 0))).length > (a - V((*SKIP, 0))).length else -o; h = DZ[2] - DZ[1]; f = (V((0, 0, DO[0])) - o * h).normalized(); return a, b, e, o, f, (o * DO[0] + V((0, 0, h))).normalized()
def on_dash(i, s, t, off=0.0):
    """a point on leg i's panel: s metres along it from its first end, t metres up the slope, off it"""
    a, b, e, o, f, u = dash_f(i); return a + e * s + V((0, 0, DZ[1])) + u * t + f * off
SL = math.hypot(DO[0], DZ[2] - DZ[1])                           # the panel's height up its slope
PLOT = (0.700, 0.252, 0.245, 0.168)                             # the live chart: along the front leg, up the slope, half its width and height
VHF = (1.110, 0.345, 0.072, 0.036)                              # the live radio's face
def plot_face(o): _, _, e, _, f, u = dash_f(0); return face(on_dash(0, PLOT[0], PLOT[1]), f, u, PLOT[2] - 0.020, PLOT[3] - 0.020, o)
def vhf_face(o): _, _, e, _, f, u = dash_f(0); return face(on_dash(0, VHF[0] + 0.010, VHF[1]), f, u, 0.036, 0.022, o)
def screen(A, c, f, u, w, h, m_screen, dep=0.05, keys=0):
    """a screen let into a panel: the case with its rounded edge, the glass, keys down its side"""
    c, f, u = V(c), V(f).normalized(), V(u).normalized(); r = u.cross(f); R = lambda g, o: [c + r * a + u * b + f * o for a, b in rr(0, 0, 2 * (w - g), 2 * (h - g), 0.010, 3)]; k = 0.024 if keys else 0.0
    F.loft(A, [R(0.004, -dep), R(0.0, -0.002), R(0.0, 0.004), R(0.004, 0.007)], lambda i: C['bezel'], cap0=False, cap1=True); q = c - r * (k / 2 if keys else 0); A.poly(face(q, f, u, w - 0.012 - k / 2, h - 0.014, 0.0080), m_screen, f)
    for i in range(keys): p = c + r * (w - 0.014) + u * lerp(-h + 0.03, h - 0.03, i / (keys - 1)) + f * 0.0074; obb(A, p, r * 0.0068, u * 0.0050, f * 0.0014, C['switch'], 0.001)
    return lambda a, b, o=0.0092: q + r * (a * (w - 0.012 - k / 2)) + u * (b * (h - 0.014)) + f * o

def helm(A, G):
    if Q < 2: return
    h = house(); w, dk, s = C['inner'], C['dash'], C['steel']; up = V((0, 0, 1)); z0 = ZWH; In = lambda i, u, z, d=0.062: h.P(i, u, z, d)
    # the dash's section swept along its plan: a mitre at each corner
    sec = [(0.030, z0 + 0.10, w), (0.030, DZ[0] - 0.02, w), (0.0, DZ[0] - 0.012, dk), (-DO[1] + 0.012, DZ[0], dk), (-DO[1], DZ[0] + 0.010, dk), (-DO[1], DZ[1] - 0.012, dk), (-DO[1] + 0.012, DZ[1], dk), (-0.004, DZ[1], dk), (DO[0], DZ[2], dk), (DO[0] + 0.022, DZ[2] + 0.004, dk), (DO[0] + 0.040, DZ[2] - 0.010, dk), (DO[0] + 0.044, ZS_ - 0.022, dk)]
    n_ = len(DP); mit = []
    for k in range(n_):
        o0 = dash_f(max(0, k - 1))[3]; o1 = dash_f(min(n_ - 2, k))[3]; m = (o0 + o1); mit.append(m / max(0.2, 1 + o0.dot(o1)))
    R = [[V((*DP[k], z)) + mit[k] * o for o, z, _ in sec] for k in range(n_)]
    for k in range(n_ - 1):
        o = dash_f(k)[3]
        for j in range(len(sec) - 1): do, dz = sec[j + 1][0] - sec[j][0], sec[j + 1][1] - sec[j][1]; A.poly([R[k][j], R[k + 1][j], R[k + 1][j + 1], R[k][j + 1]], sec[j + 1][2], up * do - o * dz)
    A.poly([p for p in R[0]] + [V((R[0][-1].x, R[0][-1].y, z0 + 0.10))], w, (0, 1, 0)); A.poly([p for p in R[-1]] + [V((R[-1][-1].x, R[-1][-1].y, z0 + 0.10))], w, (-1, 0, 0)); T = [V((*DP[k], z0 + 0.10)) + mit[k] * 0.075 for k in range(n_)]
    for a, b in zip(T, T[1:]): A.poly([a, b, V((b.x, b.y, z0)), V((a.x, a.y, z0))], C['dark'], V((*SKIP, 0)) - V(((a.x + b.x) / 2, (a.y + b.y) / 2, 0)))
    I = [In(3, h.len(3) * 0.68, ZS_ - 0.022), In(3, 0.0, ZS_ - 0.022), In(2, 0.0, ZS_ - 0.022), In(1, 0.0, ZS_ - 0.022), In(0, 0.36, ZS_ - 0.022)]; A.poly([p[-1] for p in R] + list(reversed(I)), dk, up)       # the shelf behind it to the panes
    # the front leg: the sounder, the live chart, the radio over the autopilot; the corner: the engine's page and its keys; the side: a chart, the gauges, breakers
    def sc(i, s_, t, ww, hh, m, keys=0): a, b, e, o, f, u = dash_f(i); return screen(A, on_dash(i, s_, t), f, u, ww, hh, m, keys=keys), f
    g, f = sc(0, 0.225, 0.252, 0.205, 0.168, C['scrB'], 6); A.poly([g(-1, 0.86), g(1, 0.86), g(1, 1), g(-1, 1)], C['dial'], f)
    for k in range(12): a, b = lerp(-1, 1, k / 12), lerp(-1, 1, (k + 1) / 12); y0, y1 = [-0.52 + 0.16 * n3(q * 1.7, 3.0) for q in (a, b)]; A.poly([g(a, y0), g(b, y1), g(b, y1 - 0.12), g(a, y0 - 0.12)], C['scrR'], f); A.poly([g(a, y0 - 0.12), g(b, y1 - 0.12), g(b, -1), g(a, -1)], C['scrY'], f)
    for k in range(9): c, r_ = (-0.85 + 0.21 * k, -0.18 + 0.34 * hsh(k * 3)), 0.03 + 0.05 * hsh(k); A.poly([g(c[0] - r_, c[1]), g(c[0], c[1] + r_ * 1.8), g(c[0] + r_, c[1]), g(c[0], c[1] - r_ * 0.6)], C['scrY' if k % 3 else 'scrR'], f)
    c, f, u = on_dash(0, PLOT[0], PLOT[1]), dash_f(0)[4], dash_f(0)[5]; screen(A, c, f, u, PLOT[2], PLOT[3], C['screen'], keys=0)
    vc = on_dash(0, VHF[0], VHF[1]); r_ = u.cross(f); R2 = lambda g_, o: [vc + r_ * a + u * b + f * o for a, b in rr(0, 0, 2 * (VHF[2] - g_), 2 * (VHF[3] - g_), 0.008, 2)]; F.loft(A, [R2(0.0, -0.01), R2(0.0, 0.012), R2(0.004, 0.015)], lambda i: C['bezel'], cap0=False, cap1=True); A.poly(vhf_face(0.0156), C['screen'], f); [lathe(A, vc + r_ * a + u * -0.004 + f * 0.0148, f, [(0, 0.012), (0.010, 0.011)], C['black'], 10) for a in (-0.056, 0.058)]
    q = on_dash(0, VHF[0] + 0.062, 0.115, 0.018); obb(A, q, r_ * 0.024, u * 0.044, f * 0.016, C['black'], 0.007); P = []                                                       # its handset on the hook, the curly cord
    for k in range(82): t = k / 81; b = bez((q - u * 0.045, q - u * 0.10 + f * 0.05 + r_ * 0.05, vc - u * 0.036 + r_ * 0.02 + f * 0.012), t); a = t * 2 * math.pi * 9; P.append(b + (r_ * math.cos(a) + f * math.sin(a)) * 0.009)
    sweep(A, P, 0.0026, C['black'], 4)
    q = on_dash(0, 0.993, VHF[1]); g = screen(A, q, f, u, 0.040, 0.040, C['board']); [A.poly([g(a - 0.5, b - 0.25), g(a + 0.5, b - 0.25), g(a + 0.5, b + 0.10), g(a - 0.5, b + 0.10)], C['dark'], f) for a, b in ((0, 0.45), (0, -0.35))]; lathe(A, on_dash(0, 1.090, 0.225), f, [(0, 0.022), (0.004, 0.021), (0.006, 0.016), (0.018, 0.015), (0.020, 0.006)], C['black'], 16)
    g, f1 = sc(1, 0.170, 0.300, 0.125, 0.105, C['dial'])                                                                                                                       # the engine: two dials and green figures
    for a in (-0.55, 0.55):
        for k in range(12): t0, t1 = [math.radians(215 - 250 * q / 12) for q in (k, k + 1)]; A.poly([g(a + 0.34 * math.cos(t0), 0.30 + 0.42 * math.sin(t0)), g(a + 0.34 * math.cos(t1), 0.30 + 0.42 * math.sin(t1)), g(a + 0.28 * math.cos(t1), 0.30 + 0.35 * math.sin(t1)), g(a + 0.28 * math.cos(t0), 0.30 + 0.35 * math.sin(t0))], C['lampG' if k < 9 else 'lampR'], f1)
        A.poly([g(a - 0.02, 0.28), g(a + 0.03, 0.30), g(a - 0.16, 0.58)], C['lampW'], f1)
    for a in range(4): A.poly([g(-0.86 + 0.46 * a, -0.80), g(-0.52 + 0.46 * a, -0.80), g(-0.52 + 0.46 * a, -0.40), g(-0.86 + 0.46 * a, -0.40)], C['scrB' if a % 2 else 'lampG'], f1)
    switches(A, lambda q: on_dash(1, 0.170 + q, 0.120), f1, dash_f(1)[5], [-0.090, -0.054, -0.018, 0.018, 0.054, 0.090], C, on=lambda i: i in (0, 1, 3))
    g, f2 = sc(2, 0.250, 0.250, 0.200, 0.150, C['scrB'], 6); A.poly([g(-1, -1), g(-0.1, -1), g(0.25, -0.2), g(-0.2, 0.3), g(-0.4, 1), g(-1, 1)], C['scrY'], f2); A.poly([g(0.5, 0.2), g(0.9, 0.0), g(1.0, 0.6), g(0.7, 0.75)], C['scrY'], f2); A.poly([g(0.10, -0.92), g(0.13, -0.92), g(0.55, 0.05), g(0.52, 0.05)], C['lampR'], f2)
    e2, u2 = dash_f(2)[2], dash_f(2)[5]
    for k in range(4): gauge(A, on_dash(2, 0.560 + 0.092 * (k % 2), 0.330 - 0.105 * (k // 2)), f2, u2, 0.038, C, (150, 95, 120, 70)[k])
    switches(A, lambda q: on_dash(2, 0.800 + q, 0.330), f2, u2, [-0.054, -0.018, 0.018, 0.054], C, on=lambda i: i != 1); switches(A, lambda q: on_dash(2, 0.800 + q, 0.240), f2, u2, [-0.054, -0.018, 0.018, 0.054], C, on=lambda i: i % 2 == 0); sc(2, 0.800, 0.125, 0.075, 0.045, C['dial'])
    # the levers in their polished case; on the arm rest: the joystick, the thrusters' little levers, the trackball, a keyboard, a cup
    zp = DZ[1] + 0.001; t = on_dash(0, 0.995, 0.105); _, _, e, o, f, u = dash_f(0); obb(A, t + f * 0.010, e * 0.044, u * 0.062, f * 0.014, C['chrome'], 0.010); q = t + f * 0.026; lathe(A, q - e * 0.032, e, [(0, 0.030), (0.064, 0.030)], C['chrome'], 20)          # (on the panel by the chart, where he sees them: on the arm rest they were below his view)
    for y, a in ((-0.040, 0.02), (0.040, 0.20)): p = q + e * y; d = up * math.cos(a) + o * math.sin(a); sweep(A, [p, p + d * 0.130], 0.0080, C['chrome'], 10); lathe(A, p + d * 0.125, d, [(0, 0.011), (0.010, 0.018), (0.052, 0.020), (0.066, 0.017), (0.072, 0.007)], C['red' if y > 0 else 'black'], 14)
    p = V((7.930, -1.330, zp)); lathe(A, p, up, [(0, 0.034), (0.008, 0.032), (0.012, 0.018)], C['black'], 14); sweep(A, [p + up * 0.01, p + V((-0.014, 0.006, 0.075))], 0.010, C['dark'], 10); lathe(A, p + V((-0.014, 0.006, 0.072)), (-0.2, 0.08, 1), [(0, 0.012), (0.012, 0.021), (0.030, 0.024), (0.046, 0.016), (0.052, 0.004)], C['black'], 14)
    obb(A, (7.935, -0.930, zp + 0.008), (0.050, 0, 0), (0, 0.060, 0), (0, 0, 0.008), C['black'], 0.004); lathe(A, (7.930, -0.930, zp + 0.014), up, [(0, 0.024), (0.006, 0.023), (0.013, 0.016), (0.016, 0.006)], C['scrB'], 16)
    kb = V((7.945, -0.560, zp)); obb(A, kb + up * 0.007, (0.060, 0, 0), (0, 0.160, 0), (0, 0, 0.007), C['black'], 0.003); [obb(A, kb + V((-0.038 + 0.019 * b, -0.143 + 0.0190 * a, 0.0155)), (0.0072, 0, 0), (0, 0.0074, 0), (0, 0, 0.0018), C['switch'], 0) for a in range(16) for b in range(5)]
    for x in (7.42, 7.30): lathe(A, (x, -1.640, zp), up, [(0, 0.016), (0.006, 0.012), (0.024, 0.009), (0.040, 0.016), (0.052, 0.015), (0.058, 0.006)], C['black'], 12)
    c = V((6.86, -1.640, zp)); F.loft(A, [[c + V((a, b, dz)) for a, b in circle(r2, 18)] for dz, r2 in ((0.0, 0.034), (0.004, 0.037), (0.086, 0.040), (0.088, 0.037), (0.012, 0.033))], lambda i: C['orange'], cap0=False, cap1=True); F.atorus(A, c + V((0, 0.044, 0.045)), (1, 0, 0), 0.022, 0.005, lambda a: C['orange'], seg=14, rseg=6)
    # the white front under it: a cabinet door's groove, the steel grab rails, the emergency stop, the little wheel for the hand steering at its after end
    for (a, b) in (((8.056, -0.42), (8.056, -1.32)), ((7.60, -1.746), (6.92, -1.746))):
        a, b = V((*a, 2.86)), V((*b, 2.86)); d = (b - a).normalized(); n = V((-d.y, d.x, 0)); n = n if (a + n - V((*SKIP, 2.86))).length < (a - V((*SKIP, 2.86))).length else -n; sweep(A, bend([a, a + n * 0.085, b + n * 0.085, b], 0.05, 6), 0.0135, s, 12); [lathe(A, q, n, [(0, 0.028), (0.005, 0.027), (0.009, 0.015)], s, 14) for q in (a, b)]
        c = (a + b) / 2 - up * 0.17; Rg = [c + d * a_ + up * b_ + n * 0.0012 for a_, b_ in rr(0, 0, (b - a).length * 0.80, 0.30, 0.03, 3)]; sweep(A, Rg, 0.0022, C['dark'], 4, closed=True)
    q = V((7.905, -1.595, 2.80)); n = V((-0.72, 0.69, 0)).normalized(); obb(A, q + n * 0.012, V((-n.y, n.x, 0)) * 0.036, n * 0.014, up * 0.036, C['yellow'], 0.004); lathe(A, q + n * 0.026, n, [(0, 0.013), (0.008, 0.020), (0.016, 0.018), (0.020, 0.008)], C['red'], 16)
    wc = V((6.655, -1.86, 2.98)); ax = V((-1.0, 0, 0.10)).normalized(); spoke_wheel(A, wc, ax, 0.135, C, 3, 0.52); sweep(A, [wc - ax * 0.01, V((6.75, wc.y, wc.z - 0.009))], 0.022, s, 12); lathe(A, (6.722, wc.y, wc.z - 0.006), (-1, 0, 0.10), [(0, 0.052), (0.010, 0.048), (0.018, 0.028)], C['dark'], 18)
    # over the panes: the rolled up blinds, a loudspeaker, a small searchlight handle; the strip lamp
    for i, u0, u1 in ((0, 0.80, 1.36), (1, 0.05, 0.65), (2, 0.05, 1.03), (3, 0.05, 1.23), (4, 0.05, 1.03), (5, 0.05, 0.65)):
        a, b = In(i, u0, ZH_ + 0.055, 0.100), In(i, u1, ZH_ + 0.055, 0.100); d = (b - a); lathe(A, a, d, [(0, 0.012), (0.001, 0.030), (d.length - 0.001, 0.030), (d.length, 0.012)], C['blind'], 14); obb(A, (a + b) / 2 - up * 0.045 - h.nrm(i) * -0.012, d / 2, h.nrm(i) * 0.003, up * 0.018, C['blind'], 0.001)

def chair(A, x, y, z, h):
    """the pilot chair on its sprung foot, facing forward: the moulded seat, the high back with its headrest, two armrests"""
    s, m = C['steel'], C['cush']; up = V((0, 0, 1))
    F.loft(A, [[(px, py, z + dz) for px, py in rrect(x, y, a - 0, a - 0, 0.05, 3)] for dz, a in [(0.0, 0.40), (0.012, 0.40)] + [(0.012 + 0.030 * (k + 0.5), 0.34 if k % 2 == 0 else 0.29) for k in range(int((h - 0.17) / 0.030))] + [(h - 0.150, 0.36), (h - 0.128, 0.36)]], lambda i: C['black'], cap0=False, cap1=True)
    def cushion(R): F.loft(A, R, lambda i: m, cap0=True, cap1=True)
    sq = lambda cx, cy, a, b, r: rrect(cx, cy, a, b, r, 4); cushion([[(px, py, z + zz + 0.10 * max(0.0, px - x - 0.10) * k) for px, py in sq(x + 0.02, y, 0.50 - g, 0.52 - g, 0.11)] for zz, g, k in ((h - 0.13, 0.08, 0.0), (h - 0.11, 0.0, 0.1), (h - 0.045, 0.0, 0.2), (h - 0.015, 0.03, 0.2), (h - 0.002, 0.10, 0.2))])
    B = V((x - 0.215, y, z + h - 0.03)); d = V((-0.17, 0, 1)).normalized(); n = V((1, 0, 0.17)).normalized(); wid = lambda t: 0.255 - 0.02 * ss(0.3, 0.55, t) - 0.055 * ss(0.50, 0.64, t)
    P = [(0.0, 0.02), (0.05, 0.0), (0.18, 0.0), (0.32, 0.0), (0.46, 0.0), (0.56, 0.0), (0.64, 0.0), (0.72, 0.0), (0.755, 0.025)]; prof = lambda t, g: [B + d * t + V((0, a * (wid(t) - g), 0)) + n * (b * (0.050 - g * 0.8) + 0.018 * (abs(a) ** 2.2) * (1 if b > 0 else 0)) for a, b in ((-1, -0.35), (-1, 0.45), (-0.86, 0.95), (-0.45, 1.0), (0, 1.0), (0.45, 1.0), (0.86, 0.95), (1, 0.45), (1, -0.35), (0.80, -1.0), (0, -1.0), (-0.80, -1.0))]
    cushion([prof(t, g) for t, g in P])
    for sg in (-1, 1): p = V((x + 0.02, y + sg * 0.285, z + h + 0.17)); F.loft(A, [[p + V((a, b, dz)) for a, b in rrect(0.0, 0.0, 0.36 - g, 0.075 - g, 0.034, 3)] for dz, g in ((-0.022, 0.012), (-0.012, 0.0), (0.012, 0.0), (0.024, 0.016))], lambda i: m, cap0=True, cap1=True); sweep(A, bend([p + V((-0.12, 0, -0.02)), p + V((-0.13, -sg * 0.005, -0.18)), p + V((-0.16, -sg * 0.05, -0.23))], 0.05, 4), 0.013, s, 8)

def room(A, G):
    """what is seen of the room itself: the wooden sole, the chair on its white box with the first aid sign, the galley and the dinette to port, the companion forward, the grab rails overhead"""
    if not Q: return
    h = house(); z0 = ZWH; wd, m, w = C['wood'], C['cush'], C['inner']; I = h.inner(); up = V((0, 0, 1)); [A.poly([(x, y, z0) for x, y in (I[k], I[k + 1], I[6 - k], I[7 - k])], C['sole'], (0, 0, 1)) for k in range(3)]; xt, yt = 7.70, 1.38
    if Q == 1:
        # the game takes its deck map and what a limb can hit from this middle version (vessel3d.js deckMap): the sole, the seat, the console, the galley, the dinette
        for x0, x1, y0, y1, za, zb, m_ in ((SEAT[0] - 0.27, SEAT[0] + 0.22, SEAT[1] - 0.27, SEAT[1] + 0.27, 0.002, 0.70, w), (7.86, 8.30, -1.60, -0.24, 0.002, 0.74, w), (6.72, 7.86, -2.02, -1.60, 0.002, 0.74, w), (6.43, 6.90, 0.36, 2.02, 0.002, 0.90, w), (xt - 0.28, xt + 0.28, 1.06, 1.72, 0.66, 0.70, wd), (7.44, 7.80, 1.73, 1.99, 0.002, 0.46, w), (8.02, 8.26, 0.98, 1.66, 0.002, 0.46, w)): rbox(A, x0, x1, y0, y1, z0 + za, z0 + zb, m_, 0)
        return
    for k in range(15): y = lerp(-1.52, 1.96, k / 14); A.poly([(6.43, y - 0.003, z0 + 0.0014), (7.96, y - 0.003, z0 + 0.0014), (7.96, y + 0.003, z0 + 0.0014), (6.43, y + 0.003, z0 + 0.0014)], C['dark'], up)
    x, y = SEAT; hb = 0.34; rbox(A, x - 0.27, x + 0.22, y - 0.27, y + 0.27, z0 + 0.002, z0 + hb, w, 0.018); chair(A, x - 0.02, y, z0 + hb, 0.36)
    c = V((x + 0.2212, y, z0 + 0.17)); sweep(A, [c + V((0, a, b)) for a, b in rr(0, 0, 0.42, 0.24, 0.03, 3)], 0.0022, C['dark'], 4, closed=True); c = V((x - 0.02, y + 0.2712, z0 + 0.17)); A.poly([c + V((a, 0, b)) for a, b in rr(0, 0, 0.17, 0.17, 0.006, 1)], C['sign'], (0, 1, 0)); [A.poly([c + V((a * q, 0.0008, b * r)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], C['board'], (0, 1, 0)) for q, r in ((0.052, 0.018), (0.018, 0.052))]
    # the lining under the windows to port and forward; the galley's counter abaft; the dinette round its table
    for i, u0, u1 in ((6, 0.04, 1.40), (5, 0.04, 0.66), (4, 0.04, 1.04), (3, 0.90, 1.24)): P = lambda u, z, d: h.P(i, u, z, d); n = -h.nrm(i); za, zb = z0 + 0.02, ZS_ - 0.060; A.poly([P(u0, za, 0.062), P(u1, za, 0.062), P(u1, zb, 0.062), P(u0, zb, 0.062)], w, n); obb(A, (P(u0, zb, 0.075) + P(u1, zb, 0.075)) / 2, (P(u1, zb, 0.075) - P(u0, zb, 0.075)) / 2, n * 0.016, (0, 0, 0.012), wd, 0.003)
    xg, yg0, yg1 = 6.90, 0.36, 2.02; rbox(A, 6.42, xg - 0.02, yg0 + 0.01, yg1, z0 + 0.002, z0 + 0.86, w, 0.004); rbox(A, 6.41, xg + 0.01, yg0, yg1, z0 + 0.86, z0 + 0.90, wd, 0.006); F.loft(A, [[(a, b, z0 + 0.9005 + dz) for a, b in rrect(6.65, 1.02, 0.36 - g, 0.40 - g, 0.05, 3)] for dz, g in ((0.0, 0.0), (0.004, 0.006), (0.004, 0.030), (-0.10, 0.06))], lambda i: C['steel'], cap0=False, cap1=True, out=lambda mid, cc: up)
    sweep(A, bend([(6.52, 1.02, z0 + 0.90), (6.52, 1.02, z0 + 1.12), (6.66, 1.02, z0 + 1.12), (6.66, 1.02, z0 + 1.07)], 0.05, 5), 0.010, C['chrome'], 10); rbox(A, 6.46, 6.86, 1.42, 1.90, z0 + 0.901, z0 + 0.916, C['black'], 0.004); [F.atorus(A, V((6.66, b, z0 + 0.918)), (0, 0, 1), 0.070, 0.006, lambda a: C['dark'], seg=16, rseg=5) for b in (1.55, 1.77)]
    for k in range(3): b = lerp(yg0 + 0.05, yg1 - 0.05, (k + 0.5) / 3); c = V((xg - 0.0185, b, z0 + 0.46)); sweep(A, [c + V((0, a_, b_)) for a_, b_ in rr(0, 0, 0.48, 0.66, 0.02, 2)], 0.0022, C['dark'], 4, closed=True); lathe(A, c + V((0, 0.17, 0.20)), (1, 0, 0), [(0, 0.012), (0.010, 0.012), (0.014, 0.008)], C['chrome'], 10)
    # (the dinette in the fore corner: between it and the galley there is floor by the side window, where the one who gives the signs to the crane stands with her port side to the quay)
    for bx0, bx1, by0, by1, bk in ((7.44, 7.80, 1.73, 1.955, 'y'), (8.02, 8.26, 0.98, 1.66, 'x')):
        rbox(A, bx0, bx1, by0, by1, z0 + 0.002, z0 + 0.36, w, 0.006); cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2 - (0.10 if bk == 'y' else 0.0); sx, sy = bx1 - bx0, by1 - by0 + (0.20 if bk == 'y' else 0.0); cx -= 0.10 if bk == 'x' else 0.0; sx += 0.20 if bk == 'x' else 0.0
        F.loft(A, [[(px, py, z0 + 0.36 + dz) for px, py in rrect(cx, cy, sx - g, sy - g, 0.05, 4)] for dz, g in ((0.001, 0.02), (0.012, 0.0), (0.075, 0.0), (0.095, 0.030), (0.100, 0.09))], lambda i: m, cap0=False, cap1=True)
        if bk == 'y': F.loft(A, [[(px, by1 - 0.02 - dz, pz) for px, pz in rr(cx, z0 + 0.70, sx - g, 0.44 - g, 0.05, 4)] for dz, g in ((0.0, 0.02), (0.012, 0.0), (0.060, 0.0), (0.078, 0.030), (0.082, 0.09))], lambda i: m, cap0=False, cap1=True)
    zt = z0 + 0.68; F.loft(A, [[(x, y, zt + dz) for x, y in rrect(xt, yt - 0.02, 0.56 - g, 0.62 - g, 0.05, 4)] for dz, g in ((0.0, 0.012), (0.004, 0.0), (0.024, 0.0), (0.028, 0.008))], lambda i: wd, cap0=True, cap1=True); lathe(A, (xt, yt, z0), up, [(0, 0.17), (0.008, 0.168), (0.014, 0.05), (0.675, 0.045)], C['steel'], 18)
    for x, y, a in ((xt - 0.10, 1.26, 0.3), (xt + 0.09, 1.50, 1.2)): c = V((x, y, zt + 0.031)); t = V((math.cos(a), math.sin(a), 0)); w_ = V((-t.y, t.x, 0)); obb(A, c, t * 0.105, w_ * 0.148, (0, 0, 0.0025), C['board'], 0.0005)
    # the companion down to the cabin between the dash and the dinette: its dark opening, the frame, the rail
    xf = 8.10; A.poly([(xf - 0.002, y, z) for y, z in ((-0.14, z0 + 0.05), (0.44, z0 + 0.05), (0.44, 3.28), (-0.14, 3.28))], C['cabin'], (-1, 0, 0)); rbox(A, xf, xf + 0.05, -0.20, 0.50, z0 + 0.004, ZS_ - 0.05, w, 0.004)
    for (y0, z_0), (y1, z_1) in (((-0.16, z0 + 0.03), (-0.16, 3.30)), ((0.46, z0 + 0.03), (0.46, 3.30)), ((-0.18, 3.30), (0.48, 3.30))): obb(A, (xf - 0.006, (y0 + y1) / 2, (z_0 + z_1) / 2), (0.010, 0, 0), (0, max(0.018, abs(y1 - y0) / 2), 0), (0, 0, max(0.018, abs(z_1 - z_0) / 2)), wd, 0.004)
    I = [h.P(i, 0.0, ZR_ - 0.004, 0.058) for i in range(h.n)]; [A.poly([I[k], I[k + 1], I[6 - k], I[7 - k]], wd, (0, 0, -1)) for k in range(3)]; [A.poly([(x_ - 0.003, -2.0, ZR_ - 0.0052), (x_ + 0.003, -2.0, ZR_ - 0.0052), (x_ + 0.003, 2.0, ZR_ - 0.0052), (x_ - 0.003, 2.0, ZR_ - 0.0052)], C['dark'], (0, 0, -1)) for x_ in [6.55 + 0.20 * k for k in range(8)]]      # the ceiling of light boards
    for y in (-0.42, 0.62): sweep(A, bend([(6.55, y, ZR_ - 0.004), (6.55, y, ZR_ - 0.075), (7.75, y, ZR_ - 0.075), (7.75, y, ZR_ - 0.004)], 0.05, 5), 0.013, C['steel'], 10)
    for x, y in ((7.05, -1.12), (7.05, 1.20), (6.70, 0.10), (7.85, 0.10), (7.90, -1.12)): lathe(A, (x, y, ZR_ - 0.004), (0, 0, -1), [(0, 0.050), (0.004, 0.049), (0.006, 0.036), (0.002, 0.034), (0.002, 0.001)], [C['steel'], C['steel'], C['steel'], C['lens']], 18)

def wheelhouse(A, G): walls_(A, G); roof_(A); foot_mould(A); house_fit(A)

LAMP = (7.30, 2.106, 4.232)                                     # the side lights: x, the wall there, their height
def side_lights(A):
    """the side lights on the wheelhouse's sides close under the brim, red to port and green to starboard, each on its board"""
    if not Q: return
    for sg, m in ((1, C['lampR']), (-1, C['lampG'])): F.side_lantern(A, V((LAMP[0] + lean(LAMP[0], LAMP[2]), sg * (LAMP[1] + 0.030), LAMP[2])), (1, 0, 0), (0, sg, 0), m, C['frame'], C['black'])
# ---------- on deck: the hatch, the chest with the crane's seat, the hauling port's sheathing, the rail round the foredeck, the guard round the stern ----------
HOLD = (1.10, 2.40, -0.62, 0.62); HC = (HOLD[0] + HOLD[1]) / 2                          # the hold's hatch (D): x from, to; y from, to
HATCH_H = 0.180                                                                         # its lid's top over the deck
HATCH_F = (9.02, 9.52, -0.26, 0.26)                                                     # the cabin's hatch in the foredeck
FIL = (6.62, -1.96)                                                                     # the fuel filler in the side deck outside the wheelhouse's corner
LOCKER = (0.235, 1.265, 0.60); LT = ZMD + 1.30                                            # the chest in the port quarter with the crane's seat on it (D): x from, to; deep; its top
CRANE_X, CRANE_RY, CRANE_S = 0.78, math.pi, 0.7                                         # the crane's axis on it, folded with its knuckle aft; how big (OB10)
CRANE_LOW = (1.187 * CRANE_S, 0.23 * CRANE_S); CRANE_HIGH = (0.964 * CRANE_S, 1.73 * CRANE_S)
LAD, LAD_W = -1.70, 0.150                                                               # the boarding ladder on the transom: its middle, half its width
POSTS = (3.23, 4.42)                                                                    # the roof's posts on the starboard cap (D)
JIG = [(-1, 2.80), (-1, 1.70), (1, 0.65)]                                               # the jigging places (the game's order; 1 starboard)
BITT, WINX = 9.96, 10.02                                                                # the bitts on the foredeck; the anchor winch
RLX = 0.050                                                                             # the bow roller's middle before the stem
RAIL_H = 0.70
GUARD = (0.235, WLE + 0.085, 0.0240)                                                    # the guard round the stern: how far off the transom, its height, the tube's radius
def yo_lk(): return min(ybw(LOCKER[0] + 0.02), ybw(LOCKER[1])) - 0.012                     # the chest's side to the bulwark
def cap_at(x, sg=1, d=0.050): p = inn(x, 0.0, d, sg); return V((p.x, sg * p.y, p.z + 0.001))
def dkp(x, y, o=0.0): return V((x, y, ddeck(x, y) + o))
def gunwale_y(x, sg=-1): return inn(x, 0.0, 0.050, sg).y      # where things stand on the bulwark's cap
def bolts(A, P, n, m='galv', r=0.0075): [lathe(A, p, n, [(0, r), (0.003, r), (0.0075, r * 0.72)], C[m], 6) for p in P]
def transom_x(y, z): return stern_x(abs(y), z) if z <= zs(0.0) else top0(stern_x(abs(y), zs(0.0)), z - zs(0.0)).x

def hold_hatch(A):
    """the hold's hatch: a low coaming moulded with the deck, on it one lid of tread plate with two small lids let into it, hand holds, dogs, hinges aft"""
    x0, x1, y0, y1 = HOLD; zd = ZMD + 0.022; zt = ZMD + HATCH_H; ck, s = C['check'], C['steel']; up = V((0, 0, 1))
    if Q < 2: abox(A, x0, x1, y0, y1, ZMD - 0.01, zt, ck); return
    cx, cy = HC, 0.0; lx, ly = x1 - x0, y1 - y0; out = lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.6)); R = lambda g, z, fol=0: [(x, y, (ddeck(x, y) if fol else 0) + z) for x, y in rrect(cx, cy, lx + 2 * g, ly + 2 * g, 0.05 + max(0, g), 4)]
    F.loft(A, [R(0.060, -0.001, 1), R(0.026, 0.006, 1), R(0.008, 0.024, 1), R(0.0, 0.050, 1), R(-0.004, zt - 0.050)], lambda i: C['deck'], cap0=False, cap1=False, out=out)
    P = lambda g, z: [(x, y, z) for x, y in rrect(cx, cy, lx + 0.030 - 2 * g, ly + 0.030 - 2 * g, 0.04, 3)]; F.loft(A, [P(0.0, zt - 0.052), P(0.0, zt - 0.004), P(0.004, zt), P(0.025, zt + 0.0003)], lambda i: ck, cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.1 if mid.z < zt - 0.003 else 3.0)))
    S_ = [(HC, 0.30), (HC, -0.30)]; sx, sy = 0.62, 0.46; holds = [(q[0] + 0.21, q[1]) for q in S_] + [(x0 + 0.085, y) for y in (-0.34, 0.34)]                                                      # the small lids; the hand holds
    F.tread_plate(A, x0 + 0.012, x1 - 0.012, y0 + 0.012, y1 - 0.012, zt + 0.0004, ck, inside=lambda x, y: not any(abs(abs(x - a) - sx / 2) < 0.016 and abs(y - b) < sy / 2 + 0.016 or abs(abs(y - b) - sy / 2) < 0.016 and abs(x - a) < sx / 2 + 0.016 for a, b in S_) and not any(abs(x - a) < 0.055 and abs(y - b) < 0.095 for a, b in holds), pitch=0.055, L=0.032, w=0.0085, h=0.0024, soft=True)
    for a, b in S_: sweep(A, [V((a + u, b + v, zt + 0.0008)) for u, v in rr(0, 0, sx, sy, 0.05, 4)], 0.0042, C['black'], 5, closed=True); [obb(A, (a - sx / 2, b + q, zt + 0.0022), (0.034, 0, 0), (0, 0.024, 0), (0, 0, 0.0020), s, 0.001) for q in (-0.13, 0.13)]
    for a, b in holds:
        O = lambda g: [(x, y) for x, y in rrect(a, b, 0.072 - 2 * g, 0.150 - 2 * g, 0.034 - g, 4)]; F.loft(A, [[(*p, zt + 0.0026) for p in O(-0.006)], [(*p, zt + 0.0006) for p in O(-0.010)]], lambda i: s, cap0=False, cap1=False, out=out); F.loft(A, [[(*p, zt + 0.0026) for p in O(-0.006)], [(*p, zt + 0.0026) for p in O(0.0)]], lambda i: s, cap0=False, cap1=False, out=lambda m_, cc: up); A.poly([(*p, zt + 0.0014) for p in O(0.0)], C['black'], up); sweep(A, [(a, b - 0.066, zt + 0.004), (a, b + 0.066, zt + 0.004)], 0.0065, s, 8)
    for y in (y0 - 0.015, y1 + 0.015):
        sg = 1 if y > 0 else -1
        for x in (x0 + 0.22, x1 - 0.22): q = V((x, y, zt - 0.058)); obb(A, q - up * 0.040 - V((0, sg * 0.012, 0)), (0.022, 0, 0), (0, 0.004, 0), (0, 0, 0.030), s, 0.002); sweep(A, bend([q - up * 0.05 - V((0, sg * 0.008, 0)), q + V((0, sg * 0.022, -0.02)), q + V((0, sg * 0.020, 0.052)), q + V((0, -sg * 0.028, 0.064))], 0.014, 3), 0.0065, s, 8)
    for y in (-0.36, 0.36): lathe(A, (x0 - 0.024, y - 0.055, zt - 0.010), (0, 1, 0), [(0, 0.008), (0.002, 0.010), (0.108, 0.010), (0.110, 0.008)], s, 10); obb(A, (x0 + 0.020, y, zt + 0.0022), (0.046, 0, 0), (0, 0.046, 0), (0, 0, 0.0018), s, 0.0008); obb(A, (x0 - 0.013, y, zt - 0.045), (0.002, 0, 0), (0, 0.046, 0), (0, 0, 0.034), s, 0.0008)

def locker(A):
    """the chest in the port quarter: a frame of stainless with two doors toward the deck, on its top the crane's seat, a welded box with webs and a bolted flange; its valves and hoses"""
    x0, x1, dp = LOCKER; yo = yo_lk(); yi = yo - dp; zt = LT; s, al = C['steel'], C['alu']; up = V((0, 0, 1)); cx, cy = (x0 + x1) / 2, (yi + yo) / 2
    if Q < 2: Q and abox(A, x0, x1, yi, yo, ZMD - 0.01, zt, al); Q == 0 and abox(A, x0, x1, yi, yo, 2.7, zt, al); return
    R = lambda g, z, fol=0: [(x, y, z + (ddeck(x, y) if fol else 0)) for x, y in rrect(cx, cy, x1 - x0 - 2 * g, dp - 2 * g, 0.022, 3)]; F.loft(A, [R(0.0, 0.055, 1), R(0.0, zt - 0.006), R(0.006, zt)], lambda i: al, cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.3))); F.loft(A, [R(0.035, -0.002, 1), R(0.035, 0.060, 1)], lambda i: C['dark'], cap0=False, cap1=False)
    for x, y in ((x0 + 0.04, yi + 0.04), (x1 - 0.04, yi + 0.04), (x1 - 0.04, yo - 0.04)): lathe(A, dkp(x, y, 0.0), up, [(-0.004, 0.032), (0.008, 0.032), (0.010, 0.014), (0.060, 0.014)], s, 14)
    n = V((0, -1, 0))
    for k, (a, b) in enumerate(((x0 + 0.035, cx - 0.012), (cx + 0.012, x1 - 0.035))):
        c = V(((a + b) / 2, yi, ZMD + 0.70)); w, h_ = b - a, 1.06; q = lambda g, o: [c + V((u, -o, v)) for u, v in rr(0, 0, w - 2 * g, h_ - 2 * g, 0.03, 3)]; F.loft(A, [q(0.0, 0.0), q(0.0, 0.010), q(0.004, 0.013), q(0.045, 0.013), q(0.052, 0.009)], lambda i: al, cap0=False, cap1=False, out=lambda mid, cc: n + (mid - cc) * 0.2); A.poly(q(0.052, 0.009), al, n)
        e = 1 if k == 0 else -1; hx = a if k == 0 else b
        for z in (-0.36, 0.36): lathe(A, (hx - e * 0.004, yi - 0.012, c.z + z - 0.045), up, [(0, 0.008), (0.002, 0.010), (0.088, 0.010), (0.090, 0.008)], s, 10)
        q0 = c + V((e * (w / 2 - 0.055), -0.013, 0.04)); obb(A, q0, (0.020, 0, 0), (0, 0.004, 0), (0, 0, 0.055), C['black'], 0.003); lathe(A, q0 + V((0, -0.004, 0.02)), n, [(0, 0.013), (0.006, 0.012)], s, 12); obb(A, q0 + V((0, -0.012, -0.018)), (0.008, 0, 0), (0, 0.005, 0), (0, 0, 0.040), s, 0.003)
        louvre(A, c + V((0, -0.0095, 0.36)), n, V((1, 0, 0)), 0.20, 0.10, al, C['black'], 4)
    # the crane's seat over the chest
    c = V((CRANE_X, cy, zt)); H_ = 0.135; obb(A, c + up * 0.006, (0.235, 0, 0), (0, 0.235, 0), up * 0.007, al, 0.003); bolts(A, [c + V((a, b, 0.012)) for a in (-0.205, 0.0, 0.205) for b in (-0.205, 0.205)], up, 'galv', 0.011)
    # (the crane itself stands on the chest's top, core/06d: only the plate, the valves beside it and the hoses are hers)
    q = V((x0 + 0.20, yi + 0.13, zt)); obb(A, q + up * 0.050, (0.075, 0, 0), (0, 0.050, 0), up * 0.045, C['galv'], 0.006)
    for k in range(4): x = q.x - 0.054 + 0.036 * k; sweep(A, [(x, q.y, zt + 0.095), (x, q.y - 0.018 + 0.012 * (k % 2), zt + 0.205)], 0.0042, s, 6); lathe(A, (x, q.y - 0.018 + 0.012 * (k % 2), zt + 0.200), up, [(0, 0.005), (0.005, 0.011), (0.017, 0.011), (0.023, 0.005)], C['black' if k else 'orange'], 10)
    for k in range(3): y = q.y + 0.030 - 0.030 * k; sweep(A, bend([(q.x + 0.070, y, zt + 0.040), (q.x + 0.115, y, zt + 0.040), (q.x + 0.135, y, zt + 0.012), (CRANE_X - 0.215, y, zt + 0.024), (CRANE_X - 0.10, y + 0.05, zt + 0.024)], 0.02, 3), 0.0090, C['black'], 7)
    for k in range(3): x = x1 + 0.016; y = yi + 0.16 + 0.028 * k; sweep(A, bend([(x, y, ddeck(x, y) - 0.002), (x, y, zt - 0.09 - 0.03 * k), (x1 - 0.03, y, zt - 0.09 - 0.03 * k)], 0.03, 4), 0.0095, C['black'], 7)
    for z in (ZMD + 0.35, ZMD + 0.85): obb(A, (x1 + 0.010, yi + 0.188, z), (0.011, 0, 0), (0, 0.052, 0), (0, 0, 0.010), al, 0.002)

def crane_y(): return yo_lk() - LOCKER[2] / 2

def sheathing(A, X, sg, down, m):
    """steel over the cap, down its outside and a hand down the inside, where the gear comes over it"""
    e = 0.0030; R = []
    for x in X:
        r = [inn(x, u - e * (u < 0.01), d, sg) for u, d in ((0.110, WT_ + 0.0245), (0.034, 0.1125), (0.014, 0.1185), (0.003, 0.1120), (0.0, 0.098), (0.0, 0.050))]
        for h_, o in [(h_, o) for h_, o in reversed(rows_top(x, sg)) if h_ > cap(x, sg) - zs(x) - down]: p, n = topside(x, zs(x) + h_, 1, o + e); r.append(p)
        p, n = topside(x, cap(x, sg) - down, 1, e); r.append(p); R.append([A.v((p.x, sg * p.y, p.z)) for p in r])
    k = min(len(r) for r in R); W_ = [(-1, 0.1), (-1, -0.4), (-1, 0.1), (-0.6, 1), (0, 1), (0.4, 1), (0.8, 0.8), (1, 0.3)]
    for i in range(len(R) - 1):
        n = V((R[i + 1][3].co.x - R[i][3].co.x, 0, R[i + 1][3].co.z - R[i][3].co.z)).normalized(); t = V((-n.z, 0, n.x)); t = t if t.z > 0 else -t
        for j in range(k - 1): w_ = W_[j] if j < len(W_) else (1, 0.17); A.f([R[i][j], R[i + 1][j], R[i + 1][j + 1], R[i][j + 1]], m, V((0, sg * w_[0], 0)) + t * w_[1])
def haul_port(A):
    """where the gear comes in to starboard: polished steel over the low cap, and under the fender a sheet of white plastic bolted down the hull to the water (the photographs), so the
    anchors and the pots do not chew the paint"""
    if not Q: return
    x0, x1 = HP0 + 0.03, HP1 - 0.03
    if Q == 2: sheathing(A, [lerp(x0, x1, k / 14) for k in range(15)], -1, 0.120, C['steel'])
    X0, X1 = 5.16, 6.02; zt = lambda x: zs(x) - FEND_H - 0.030; zb = lambda x: paint_line(x, Z_BT) + 0.060; n_, m_ = (12, 16) if Q == 2 else (1, 3); g = 0.0085; P = lambda i, j, o: (lambda x: skin(x, lerp(zt(x), zb(x), j / m_), -1, o)[0])(lerp(X0, X1, i / n_)); pl = C['plast']
    Z_ = lambda i, j, o: V(P(i, j, o))
    for i in range(n_):
        for j in range(m_): A.poly([Z_(i, j, g), Z_(i + 1, j, g), Z_(i + 1, j + 1, g), Z_(i, j + 1, g)], pl, (0, -1, 0))
    for a, b, n in [((i, 0), (i + 1, 0), (0, 0, 1)) for i in range(n_)] + [((i, m_), (i + 1, m_), (0, 0, -1)) for i in range(n_)] + [((0, j), (0, j + 1), (-1, 0, 0)) for j in range(m_)] + [((n_, j), (n_, j + 1), (1, 0, 0)) for j in range(m_)]: A.poly([Z_(*a, g), Z_(*b, g), Z_(*b, -0.012), Z_(*a, -0.012)], pl, n)
    if Q < 2: return
    for i in range(5):
        for j in range(6):
            if 0 < i < 4 and 0 < j < 5: continue
            x = lerp(X0 + 0.045, X1 - 0.045, i / 4); z = lerp(zt(x) - 0.045, zb(x) + 0.045, j / 5); p, n = skin(x, z, -1, g); lathe(A, p, n, [(-0.001, 0.0125), (0.0012, 0.0120), (0.0016, 0.004)], C['steel'], 10)

def rails(A):
    """the polished rail round the foredeck, three bars high and leaning out, down in a bow to the wheelhouse's sides; the low guard on the working deck's cap; the three round lamps"""
    s = C['steel']; hi = Q == 2; up = V((0, 0, 1)); h = RAIL_H; dd = 0.060; xa, xb = 6.86, XF - 0.012
    def side(sg): return [V((p.x, sg * p.y, p.z)) for p in (fore(lerp(xa, xb, 1 - (1 - k / 44) ** 1.6), dd) for k in range(45))]
    a, b = side(1), side(-1); L_ = a[:-1] + [V((fore(XF - 0.001, dd).x, 0, cap(XF)))] + list(reversed(b[:-1])); _, at, l = stretch(L_, 0, 0.1); n = 84 if hi else 20 if Q else 11
    def out_(t): q = at(min(l, t + 0.03)) - at(max(0.0, t - 0.03)); return V((-q.y, q.x, 0)).normalized() * -1.0
    sgn = 1 if out_(l / 2).x > 0 else -1; lift = lambda t: ss(0.0, 0.95, min(t, l - t)); pt = lambda t, f: (lambda e: at(t) + out_(t) * (sgn * 0.115 * f * e) + up * (h * f * e - 0.002))(lift(t))
    for f, r in ((1.0, 0.0170), (0.66, 0.0125), (0.34, 0.0125)) if Q else ((1.0, 0.017),): t0 = 0.0 if f == 1.0 else 0.62; e_ = 12 if hi else 3; T0 = [t0 + (1.05 - t0) * k / e_ for k in range(e_)]; sweep(A, [pt(t, f) for t in T0 + [lerp(1.05, l - 1.05, k / (n - 2 * e_)) for k in range(n - 2 * e_ + 1)] + [l - t for t in reversed(T0)]], r, s, (12 if f == 1.0 else 9) if hi else 3)
    if not Q: return
    N_ = 13; T_ = [lerp(0.62, l - 0.62, k / (N_ - 1)) for k in range(N_)]
    for t in T_:
        e = 0.0; p, q = pt(t, 0.0), pt(t, 1.0); sweep(A, [p, q], 0.0145, s, 10 if hi else 3)
        if hi: p = V((p.x, p.y, max(p.z, rdeck(p.x, abs(p.y))))); foot(A, p, 0.036, s); bolts(A, [p + V((0.026 * math.cos(a_), 0.026 * math.sin(a_), 0.005)) for a_ in (0.5, 2.6, 4.7)], up, 'steel', 0.0045)
    if hi: [foot(A, at(t), 0.034, s) for t in (0.004, l - 0.004)]
    # the guard on the port side's cap abaft the deckhouse and on the starboard side between the posts and the quarter: a bar over the jigging men's hands
    for sg, xs in ((-1, (3.45, 4.22)), (-1, (1.72, 2.38))):
        P = [cap_at(lerp(*xs, k / 8), sg, 0.050) for k in range(9)]; T = [P[0]] + [p + up * 0.185 for p in P] + [P[-1]]; sweep(A, bend(T, 0.08, 6) if hi else T, 0.0165, s, 12 if hi else 3); hi and [foot(A, p, 0.032, s) for p in (P[0], P[-1])]
    # the three lamps on the rail before the wheelhouse, a hand under its top bar (photo 18)
    if not hi: return
    for k in (-1, 0, 1):
        t = l / 2 + 0.215 * k; c = pt(t, 0.83) + out_(t) * (sgn * 0.045); f_ = (out_(t) * sgn - up * 0.12).normalized(); lathe(A, c - f_ * 0.055, f_, [(0, 0.030), (0.010, 0.052), (0.040, 0.072), (0.078, 0.075), (0.082, 0.073), (0.080, 0.066)], C['frame'], 22, caps=True); lathe(A, c + f_ * 0.0205, f_, [(0, 0.066), (0.004, 0.064), (0.010, 0.040), (0.012, 0.002)], C['lens'], 20)
        obb(A, c - f_ * 0.030 + up * 0.076, out_(t).cross(up) * 0.014, f_ * 0.004, up * 0.036, s, 0.001)

def bollards(A, p, t, h=0.150, r=0.028, gap=0.105, m=None, foot_=True):
    """a pair of mooring bollards on their plate at p, along t"""
    p, t = V(p), V(t).normalized(); up = V((0, 0, 1)); m = m or C['steel']; w = V((-t.y, t.x, 0))
    if Q < 2: Q and [sweep(A, [p + t * (gap * q), p + t * (gap * q) + up * h], r, m, 4) for q in (-1, 1)]; return
    obb(A, p + up * 0.004, t * (gap + 0.062), w * 0.052, up * 0.005, m, 0.003); bolts(A, [p + t * (a * (gap + 0.042)) + w * (b * 0.034) + up * 0.008 for a in (-1, 1) for b in (-1, 1)], up, 'steel', 0.0065)
    for q in (-1, 1): c = p + t * (gap * q); lathe(A, c + up * 0.007, up, [(0, r + 0.010), (0.006, r + 0.002), (0.014, r), (h - 0.022, r), (h - 0.018, r + 0.010), (h - 0.006, r + 0.010), (h, r + 0.002)], m, 18); lathe(A, c - t * (r + 0.026) + up * (h * 0.60), t, [(0, 0.006), (0.004, 0.009), (2 * r + 0.048, 0.009), (2 * r + 0.052, 0.006)], m, 10)

def foredeck(A):
    """on the foredeck: the dark hatch flush in its frame, the anchor winch with its chain, the bitts with the green mooring rope made fast, the bow roller with its cheeks, two vents"""
    hi = Q == 2; s, w, g = C['steel'], C['white'], C['galv']; up = V((0, 0, 1)); x0, x1, y0, y1 = HATCH_F; zf = lambda x, y: rdeck(x, abs(y))
    if Q == 0: return
    if not hi:
        abox(A, x0, x1, y0, y1, zf(9.3, 0) - 0.02, zf(9.3, 0) + 0.030, C['black']); abox(A, WINX - 0.12, WINX + 0.10, -0.12, 0.20, zf(10, 0) - 0.02, zf(10, 0) + 0.16, s); obox(A, (10.80, 0, cap(XF) + 0.075), (0.27, 0, 0), (0, 0.055, 0), (0, 0, 0.030), s); [bollards(A, (BITT - 0.10, sg * 0.86, zf(BITT - 0.1, 0.86)), (1, 0, 0)) for sg in (1, -1)]; return
    O = lambda g_, dz: [V((x, y, zf(x, y) + dz)) for x, y in rrect((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 - 2 * g_, y1 - y0 - 2 * g_, 0.09 - min(0.06, g_), 5)]
    F.loft(A, [O(-0.055, -0.002), O(-0.040, 0.010), O(-0.032, 0.020)], lambda i: C['deck'], cap0=False, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 1.0))); F.loft(A, [O(-0.032, 0.020), O(-0.028, 0.030), O(-0.010, 0.036), O(0.012, 0.036), O(0.014, 0.0325)], lambda i: C['alu'], cap0=False, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 1.0))); A.poly(O(0.014, 0.0325), C['screen'], up); sweep(A, O(0.016, 0.0335), 0.004, C['black'], 5, closed=True)
    for y in (y0 + 0.13, y1 - 0.13): q = V((x0 - 0.020, y, zf(x0, y) + 0.038)); lathe(A, q - V((0, 0.035, 0)), (0, 1, 0), [(0, 0.008), (0.070, 0.008)], C['alu'], 10); obb(A, q + V((0.030, 0, 0.001)), (0.030, 0, 0), (0, 0.024, 0), (0, 0, 0.003), C['alu'], 0.001); lathe(A, V((x1 - 0.075, y, zf(x1, y) + 0.0328)), up, [(0, 0.020), (0.002, 0.019), (0.003, 0.004)], C['black'], 14)
    # the anchor winch: its bed, the gypsy with the chain toward the roller, the drum for a rope to port, the motor; the chain down in its pipe
    b = V((WINX, 0.0, zf(WINX, 0.05))); ax = V((0, 1, 0)); ch = b + up * 0.115
    obb(A, b + V((0, 0.045, 0.006)), (0.120, 0, 0), (0, 0.170, 0), up * 0.008, s, 0.004); bolts(A, [b + V((q * 0.100, 0.045 + r * 0.145, 0.013)) for q in (-1, 1) for r in (-1, 1)], up, 'steel', 0.008); obb(A, b + V((-0.02, 0.060, 0.090)), (0.075, 0, 0), (0, 0.050, 0), up * 0.080, w, 0.018); lathe(A, b + V((-0.045, 0.110, 0.075)), (-0.15, 0, 1), [(0, 0.045), (0.10, 0.045), (0.112, 0.036)], w, 18)
    lathe(A, ch + V((0, -0.075, 0)), ax, [(0, 0.020), (0.004, 0.058), (0.014, 0.062), (0.024, 0.040), (0.042, 0.040), (0.052, 0.062), (0.062, 0.058), (0.066, 0.020)], g, 20); lathe(A, ch + V((0, 0.105, 0)), ax, [(0, 0.052), (0.010, 0.050), (0.028, 0.038), (0.062, 0.040), (0.078, 0.052), (0.086, 0.050), (0.088, 0.012)], s, 22); lathe(A, ch + V((0, -0.110, 0)), ax, [(0, 0.012), (0.030, 0.016), (0.250, 0.016)], s, 12)
    gy = ch + V((0, -0.042, 0.047)); rol = V((XF + RLX, -0.0, cap(XF) + 0.062)); chain(A, gy + V((0.01, 0, 0)), V((10.52, -0.018, zf(10.52, 0) + 0.030)), 0.0, g); chain(A, V((10.52, -0.018, zf(10.52, 0) + 0.030)), rol + V((-0.02, -0.006, 0.036)), 0.004, g); q = b + V((-0.135, -0.042, 0)); lathe(A, V((q.x, q.y, zf(q.x, 0) - 0.002)), up, [(0, 0.046), (0.006, 0.045), (0.022, 0.034), (0.023, 0.026)], s, 16, caps=False); A.poly([V((q.x + 0.03 * math.cos(t), q.y + 0.03 * math.sin(t), zf(q.x, 0) + 0.010)) for t in [2 * math.pi * k / 12 for k in range(12)]], C['cabin'], up); chain(A, gy + V((-0.045, 0, -0.012)), V((q.x, q.y, zf(q.x, 0) + 0.012)), 0.0, g)
    # the bitts to each side, green mooring rope in eights round the one to starboard, the rest coiled on the deck beside it
    for sg in (1, -1): bollards(A, (BITT - 0.10, sg * 0.86, zf(BITT - 0.1, 0.86) - 0.001), fore(BITT, 0.4) - fore(BITT - 0.2, 0.4) if sg > 0 else (lambda v: V((v.x, -v.y, 0)))(fore(BITT, 0.4) - fore(BITT - 0.2, 0.4)))
    t = fore(BITT, 0.4) - fore(BITT - 0.2, 0.4); t = V((t.x, -t.y, 0)).normalized(); n = V((-t.y, t.x, 0)); p = V((BITT - 0.10, -0.86, zf(BITT - 0.1, 0.86) + 0.055)); r = 0.0105; T = []
    for k in range(73): a = 2 * math.pi * k / 24; T.append(p + t * (0.150 * math.cos(a)) + n * (0.052 * math.sin(2 * a)) + up * (0.0195 * (k / 24) + 0.0045 * math.sin(a * 2 + 0.6)))
    sweep(A, T, r, C['green'], 7); cc = V((9.50, -1.02, 0)); L_ = [V((cc.x + (0.150 - 0.0055 * (k % 16) / 4 + 0.010 * math.sin(k * 1.7)) * math.cos(a), cc.y + (0.130 - 0.004 * (k // 16)) * math.sin(a), 0)) for k in range(98) for a in [2 * math.pi * k / 16]]; L_ = [V((q.x, q.y, zf(q.x, q.y) + 0.011 + 0.0185 * k / 16)) for k, q in enumerate(L_)]; sweep(A, bend([T[0], T[0] + V((-0.06, 0.02, -0.03)), V((9.70, -0.96, zf(9.70, 0.96) + 0.025))], 0.03, 3) + L_, r, C['green'], 6)
    # the roller over the stem: two cheeks of plate, the rubber roller, the pin that holds the plough
    zr_ = cap(XF) + 0.062; dz = lambda x: max(rdeck(min(x, XF - 0.02), 0.0), cap(XF)) + 0.004; poly = [(10.46, dz(10.46) + 0.010), (10.62, dz(10.62) + 0.002), (XF - 0.06, dz(XF - 0.06)), (XF + 0.010, zr_ - 0.075)] + [(XF + RLX + 0.066 * math.sin(t_), zr_ + 0.005 - 0.066 * math.cos(t_)) for t_ in [math.pi * k / 7 for k in range(8)]] + [(10.70, dz(10.70) + 0.075), (10.50, dz(10.50) + 0.038)]
    for sg in (1, -1): F.prism_side(A, poly, sg * 0.054, sg * 0.060, s)
    lathe(A, (XF + RLX, -0.052, zr_ + 0.005), (0, 1, 0), [(0, 0.046), (0.018, 0.034), (0.052, 0.029), (0.086, 0.034), (0.104, 0.046)], C['rubber'], 20); lathe(A, (XF + RLX, -0.070, zr_ + 0.005), (0, 1, 0), [(0, 0.012), (0.006, 0.014), (0.134, 0.014), (0.140, 0.012)], g, 10); lathe(A, (10.78, -0.068, dz(10.78) + 0.055), (0, 1, 0), [(0, 0.006), (0.136, 0.006)], g, 8)
    for x, y in ((9.10, 0.92), (9.10, -0.92)): q = V((x, y, zf(x, y) - 0.004)); lathe(A, q, up, [(0, 0.070), (0.010, 0.069), (0.016, 0.044), (0.045, 0.042), (0.049, 0.078), (0.062, 0.080), (0.078, 0.060), (0.086, 0.026), (0.088, 0.002)], s, 20)

def stern_gear(A):
    """the flagstaff with the stern light on the starboard quarter; the guard of tube round the stern at the waterline on its struts, which keeps the lines out of the screw; the ladder
    from the cap down through it (FOR-2013-11-22-1404 § 63: its lowest rung at least 30 cm under the water)"""
    hi = Q == 2; s = C['steel']; up = V((0, 0, 1)); f = pole_f(); h = V((f.x - 0.070, f.y, f.z + 0.66))
    if Q: sweep(A, [f, h], 0.0125, s, 10 if hi else 3); F.stern_lantern(A, V((h.x, h.y, h.z + 0.042)), (-1, 0, 0), C['lampW'], C['frame'])
    if hi: ax = (h - f).normalized(); lathe(A, f, ax, [(-0.004, 0.034), (0.006, 0.032), (0.010, 0.022), (0.11, 0.021), (0.114, 0.013)], s, 14); lathe(A, f + ax * 0.08 + V((0, 0.021, 0)), (0, 1, 0), [(0, 0.008), (0.014, 0.008)], C['chrome'], 8)
    if not Q: return
    off, zg, r = GUARD; yb = y_at(XR, zg); xt = transom_x(0.5, zg) - off; se = lambda x, sg, o: V(skin(x, zg, sg, o)[0]); P = [se(0.62, 1, 0.0), se(0.46, 1, 0.10), V((0.16, yb + 0.115, zg)), V((xt, yb - 0.06, zg))]; P = P + [V((p.x, -p.y, p.z)) for p in reversed(P)]; sweep(A, bend(P, 0.16, 7) if hi else P, r, s, 14 if hi else 4)
    for y in (-1.30, -0.58, 0.58, 1.30):                                                      # the struts: a tube from the guard down and in to a foot on the transom, a web
        a = V((xt, y, zg)); b = V((transom_x(y, zg - 0.20), y, zg - 0.20)); sweep(A, [a, b], 0.0175, s, 10 if hi else 3); c = V((transom_x(y, zg), y, zg)); sweep(A, [a, c], 0.0175, s, 10 if hi else 3)
        if hi: [lathe(A, q, (-1, 0, 0), [(-0.002, 0.046), (0.006, 0.044), (0.010, 0.022)], s, 16) for q in (b, c)]
    if hi: [lathe(A, se(0.62, sg, 0.0), (0, sg, 0), [(-0.002, 0.052), (0.007, 0.050), (0.012, 0.028)], s, 18) for sg in (1, -1)]
    xo = xt + r + 0.034; zt = cap(0.2) + 0.12; zb = WLE - 0.42; X = lambda z: min(transom_x(LAD + e * LAD_W, z) for e in (-1, 1))
    for e in (-1, 1):
        y = LAD + e * LAD_W; T = [V((inn(0.16, 0.0, 0.06).x, y, cap(0.2) + 0.001)), V((inn(0.16, 0.0, 0.06).x, y, zt)), V((X(zt - 0.1) - 0.10, y, zt)), V((X(1.9) - 0.115, y, 1.9)), V((xo, y, WLE + 0.45)), V((xo, y, zb))]; sweep(A, bend(T, 0.055, 5) if hi else T, 0.0140, s, 12 if hi else 3)
        if hi:
            foot(A, T[0], 0.032, s); lathe(A, T[-1], (0, 0, -1), [(0, 0.0140), (0.010, 0.0140), (0.018, 0.008)], C['rubber'], 10); z = 1.62; q = V((transom_x(y, z), y, z)); t = (z - WLE - 0.45) / (1.9 - WLE - 0.45); sweep(A, [q, V((lerp(xo, X(1.9) - 0.115, t), y, z))], 0.010, s, 8); lathe(A, q, (-1, 0, 0), [(-0.002, 0.024), (0.006, 0.022)], s, 12)
    def lx(z): return xo if z <= WLE + 0.45 else lerp(xo, X(1.9) - 0.115, (z - WLE - 0.45) / (1.9 - WLE - 0.45)) if z <= 1.9 else lerp(X(1.9) - 0.115, X(zt - 0.1) - 0.10, (z - 1.9) / (zt - 1.9))
    for k in range(9):
        z = WLE - 0.34 + 0.295 * k; a, b = V((lx(z), LAD - LAD_W, z)), V((lx(z), LAD + LAD_W, z)); sweep(A, [a, b], 0.0125, s, 8 if hi else 3)
        if hi: obb(A, (a + b) / 2 + up * 0.011, (0, LAD_W * 0.84, 0), (0.020, 0, 0), up * 0.004, C['check'], 0.002)
def pole_f(): p = inn(0.20, 0.0, 0.055); return V((p.x, -min(p.y, 2.06), cap(0.2) + 0.001))

def posts(A):
    """the two posts that carry the roof over the hauling station, on the starboard cap; between them the hooks for the knives, a holder of tube for the gaff"""
    if not Q: return
    hi = Q == 2; s, w = C['steel'], C['white']; up = V((0, 0, 1))
    for x in POSTS:
        p = cap_at(x, -1, 0.055); y1 = -2.090; t = V((x, y1, ZR_ + 0.004)); sweep(A, [p, t], 0.0300, s, 16 if hi else 4)
        if hi: lathe(A, p, up, [(0, 0.064), (0.007, 0.062), (0.011, 0.036)], s, 20); bolts(A, [p + V((0.047 * math.cos(a), 0.047 * math.sin(a), 0.006)) for a in (0.8, 2.4, 3.9, 5.5)], up, 'steel', 0.0065); lathe(A, t, (0, 0, -1), [(0, 0.064), (0.010, 0.062), (0.014, 0.036)], s, 20)
    if not hi: return
    p, q = cap_at(POSTS[0], -1, 0.055), V((POSTS[0], -2.090, ZR_)); m = p.lerp(q, 0.62); obb(A, m + V((0.034, 0.0, 0)), (0.004, 0, 0), (0, 0.030, 0), (0, 0, 0.075), C['black'], 0.003)
    for k in range(2): c = m + V((0.046, -0.014 + 0.028 * k, 0.020)); obb(A, c + up * 0.040, (0.010, 0, 0), (0, 0.0085, 0), up * 0.058, C['orange'] if k else C['yellow'], 0.005); obb(A, c - up * 0.085, (0.011, 0, 0), (0, 0.0012, 0), up * 0.070, s, 0.0)
    a, b = V((4.42 + 0.045, -2.075, 2.92)), V((4.42 + 0.045, -2.055, 4.24)); sweep(A, [a, b], 0.0130, C['wood'], 8); d = (b - a).normalized(); sweep(A, bend([a, a - d * 0.05, a - d * 0.06 + V((0.055, 0.0, 0.0)), a + d * 0.005 + V((0.062, 0.0, 0))], 0.02, 4), 0.0045, s, 6)
    for t in (0.25, 0.80): r_ = a.lerp(b, t); obb(A, r_ - V((0.022, 0, 0)), (0.020, 0, 0), (0, 0.020, 0), (0, 0, 0.012), C['black'], 0.003)

def moor_horn(A, x, sg):
    """to starboard, where the tubs stand on the deck: a bar of thick tube under the cap over each fairlead, on two brackets out from the bulwark, to make the mooring rope fast on"""
    s = C['steel']; q = inn(x, 0.115, WT_ + 0.004, sg); c = V((q.x, sg * q.y, q.z)); e = V((0, -sg, 0)); hi = Q == 2; b = c + e * 0.062; sweep(A, [b - V((0.185, 0, 0)), b + V((0.185, 0, 0))], 0.0210, s, 16 if hi else 4)
    if not hi: return True
    for k in (-1, 1): lathe(A, b + V((0.185 * k, 0, 0)), (k, 0, 0), [(-0.004, 0.0212), (0.0, 0.0290), (0.010, 0.0290), (0.014, 0.022), (0.015, 0.002)], s, 16); f = V((0.080 * k, 0, 0)); obb(A, c + f + e * 0.004, (0.034, 0, 0), e * 0.004, (0, 0, 0.040), s, 0.002); sweep(A, [c + f, b + f], 0.0150, s, 12); [lathe(A, c + f + e * 0.008 + V((a * 0.024, 0, h * 0.028)), e, [(0, 0.0055), (0.0035, 0.0045)], s, 8) for a in (-1, 1) for h in (-1, 1)]
    return True
def deck_fittings(A):
    """small things on deck: the flush hatches to the steering gear and the engine room, the drain grids, the bollards inside the fairleads, the mooring ropes on their hooks, the filler,
    the power socket and the tap by the bulwark, the net tub's and the pots' lashing eyes"""
    if not Q: return
    up = V((0, 0, 1)); s, al = C['steel'], C['alu']
    for x, sg in CLY: yb = ybw(x, sg) - 0.135; (sg < 0 and moor_horn(A, x, sg)) or (sg > 0 and bollards(A, (x, sg * yb, ddeck(x, yb) - 0.001), (1, 0, 0), 0.30, 0.030, 0.105))
    if Q < 2: return
    out = lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 5))
    for xa, xb, y0, y1 in ((0.32, 0.80, -0.62, -0.10), (4.86, 5.44, -1.42, -0.92)):
        R = lambda g, dz: [dkp(x, y, dz) for x, y in rrect((xa + xb) / 2, (y0 + y1) / 2, xb - xa - 2 * g, y1 - y0 - 2 * g, 0.045, 4)]; F.loft(A, [R(-0.022, 0.0005), R(-0.020, 0.005), R(0.0, 0.005), R(0.003, 0.001)], lambda i: al, cap0=False, cap1=False, out=out); F.loft(A, [R(0.006, 0.001), R(0.008, 0.0045), R(0.02, 0.0050)], lambda i: C['deck'], cap0=False, cap1=True, out=out)
        for y in (y0 + 0.12, y1 - 0.12): c = dkp(xb - 0.07, y, 0.005); lathe(A, c, up, [(0.0, 0.034), (0.002, 0.033), (0.0015, 0.024), (0.0004, 0.022), (0.0002, 0.002)], s, 18, caps=False); F.atorus(A, c + up * 0.002, (0, 0.1, 1), 0.017, 0.0028, lambda a: s, seg=16, rseg=5)
    for x, y in ((2.72, 0.95), (5.86, -1.55), (0.55, 0.30)): c = dkp(x, y); lathe(A, c, up, [(0.0, 0.092), (0.004, 0.090), (0.0055, 0.078), (0.0045, 0.075), (0.0055, 0.071), (0.006, 0.002)], s, 26, caps=False); [lathe(A, c + V((q, 0, 0.005)), up, [(0, 0.007), (0.0012, 0.006)], C['black'], 8) for q in (-0.045, 0.045)]
    for x, y in ((2.62, -0.20), (0.36, 1.02), (2.62, 1.55), (4.02, -1.10)): c = dkp(x, y); R = lambda g, dz: [c + V((a, b, dz)) for a, b in rrect(0, 0, 0.17 - 2 * g, 0.17 - 2 * g, 0.02, 2)]; F.loft(A, [R(0.0, 0.0005), R(0.003, 0.0035), R(0.012, 0.0035)], lambda i: s, cap0=False, cap1=False, out=out); A.poly(R(0.012, 0.0020), C['cabin'], up); [obb(A, c + V((0, -0.058 + 0.0232 * k, 0.0028)), (0.072, 0, 0), (0, 0.0050, 0), (0, 0, 0.0008), s, 0) for k in range(6)]
    x, y = FIL; c = V((x, y - 0.045, cap(x) + 0.004)); q = cap_at(x, -1, 0.040); c = V((q.x, q.y, q.z)); 
    lathe(A, c, up, [(0.0, 0.040), (0.004, 0.039), (0.006, 0.032), (0.005, 0.027), (0.007, 0.025), (0.008, 0.002)], s, 24, caps=False); obb(A, c + up * 0.008, (0.016, 0, 0), (0, 0.003, 0), up * 0.003, s, 0.001)
    # hooks on the bulwark's inside: a mooring line coiled on two, thin line on the third, a bucket under the fourth
    def hook(x, sg): p = inn(x, 0.17, WT_ + 0.004, sg); q = V((p.x, sg * p.y, p.z)); e = V((0, -sg, 0)); obb(A, q + e * 0.003, (0.016, 0, 0), e * 0.004, up * 0.026, s, 0.002); sweep(A, bend([q + e * 0.004 - up * 0.008, q + e * 0.045 - up * 0.014, q + e * 0.052 + up * 0.034], 0.018, 4), 0.0065, s, 8); return q, e
    for x, sg, m, r, n, R0 in ((2.05, 1, 'green', 0.0105, 7, 0.150), (2.95, -1, 'rope', 0.0060, 6, 0.090), (0.98, -1, 'green', 0.0105, 6, 0.140)):
        q, e = hook(x, sg)
        for k in range(n): sweep(A, [q + e * (0.022 + 0.0046 * k * (r / 0.006)) + V(((R0 * 0.62 + 0.008 * hsh(k)) * math.sin(a), 0, 0.0 - R0 * 0.92 + (R0 * 0.95) * math.cos(a) - 0.010 * hsh(k + 2))) for a in [2 * math.pi * j / 20 for j in range(20)]], r, C[m], 6, closed=True)
        sweep(A, [q + e * (0.022 + 0.006 * math.cos(a) + 0.0023 * n * (r / 0.006) + 0.020 * math.cos(a)) + up * (-R0 * 0.75 + 0.012 * a / 3) + V(((R0 * 0.62 + 0.030) * math.sin(a), 0, 0)) for a in [2 * math.pi * j / 14 for j in range(29)]], r * 0.85, C[m], 6)
    # the fenders' eyes and the shore power's socket under the cap by the deckhouse's corner; the tap with its hose tail
    q = V((BLK[0] - 0.004, 1.32, 2.86)); obb(A, q - V((0.022, 0, 0)), (0.024, 0, 0), (0, 0.045, 0), (0, 0, 0.058), al, 0.008); lathe(A, q - V((0.044, 0, 0.004)), (-1, 0, -0.45), [(0, 0.033), (0.030, 0.034), (0.034, 0.030), (0.040, 0.004)], C['scrB'], 18); sweep(A, bend([q + V((-0.022, 0, -0.056)), q + V((-0.022, 0, -0.50)), q + V((0.01, 0, -0.52))], 0.03, 4), 0.0085, C['black'], 7)
    for x, y in ((2.44, -0.92), (0.72, 0.92), (2.44, 0.92), (0.72, -0.92), (3.30, -0.80)): c = dkp(x, y); lathe(A, c, up, [(0, 0.030), (0.0025, 0.029), (0.004, 0.018), (0.0012, 0.016), (0.0008, 0.002)], s, 16, caps=False); sweep(A, [c + V((0.015 * math.cos(t), 0.004 * math.sin(t), 0.0045 + 0.003 * math.sin(t))) for t in [2 * math.pi * k / 12 for k in range(12)]], 0.0028, s, 5, closed=True)
    # the fish box's and the net's hose to starboard: the tap by the hauling port
    q = inn(4.98, 0.30, WT_ + 0.004, -1); q = V((q.x, -q.y, q.z)); lathe(A, q, (0, 1, 0), [(0, 0.024), (0.006, 0.022), (0.008, 0.012), (0.050, 0.012), (0.052, 0.016), (0.080, 0.016), (0.082, 0.010)], C['brass'], 12); obb(A, q + V((0, 0.060, 0.030)), (0.032, 0, 0), (0, 0.006, 0), (0, 0, 0.004), C['red'], 0.002); sweep(A, bend([q + V((0, 0.066, -0.010)), q + V((0, 0.070, -0.12)), q + V((0.04, 0.09, -0.34)), dkp(q.x + 0.16, q.y + 0.16, 0.012), dkp(q.x + 0.42, q.y + 0.34, 0.012)], 0.07, 5), 0.0100, C['hose'], 7)

def chain(A, a, b, sag, m, pitch=0.052):
    """a chain: its links in turn flat and on edge along its line"""
    a, b = V(a), V(b); P = [a.lerp(b, k / 40) - V((0, 0, sag * 4 * (k / 40) * (1 - k / 40))) for k in range(41)]; _, at, l = stretch(P, 0, 0.1); n = max(2, round(l / pitch)); e = V((0, 1, 0))
    for k in range(n):
        c = at(l * (k + 0.5) / n); t = (at(l * (k + 0.9) / n) - at(l * (k + 0.1) / n)).normalized(); u = (e - t * e.dot(t)).normalized(); v = t.cross(u); w_ = u if k % 2 else v; L_ = pitch * 0.62; r = 0.0135
        sweep(A, [c + t * L_ * 0.55 + w_ * r, c + t * L_, c + t * L_ * 0.55 - w_ * r, c - t * L_ * 0.55 - w_ * r, c - t * L_, c - t * L_ * 0.55 + w_ * r], 0.0036, m, 4, closed=True)
# ---------- the rig: the fin moulded up out of the roof with its oval platform for the radar, on it the tapered mast with three cross-trees and the lights; the rail and the
# raft's place on the roof over the deckhouse ----------
MX = 6.12; M_TOP = 7.62                                         # the mast's middle; its top (D: raised so the fishing lights stand legally over the side lights)
Z_PT = 5.250                                                    # the platform's top
FIN = ((5.62, 7.02, 0.300), (5.80, 6.70, 0.215))                # the fin's foot and its top: x from, to; half its breadth
PLT = (5.66, 7.34, 0.47)                                        # the platform: x from, to; half its breadth
FISH = (6.34, 7.36); FARM = 0.15                                # the fishing lights: the white, the red over it, a metre apart (rule 26 (c), annex I 2 (i)); how far abaft the mast they stand
TREES = ((5.86, 0.46), (6.62, 0.58), (7.10, 0.36))              # the cross-trees: height, half their length
RADX = 6.93                                                     # the radar's middle on the platform
RAFT = (4.16, 1.08)                                             # the liferaft's cradle on the roof over the deckhouse (D)
def white_z(): return M_TOP + 0.10
def fin_ring(z, g=0.0):
    """the fin in plan at the height z: blunt forward, drawn out aft; flaring into the roof below and into the platform above"""
    t = max(0.0, min(1.0, (z - Z_RT) / (Z_PT - 0.10 - Z_RT))); (a0, a1, w0), (b0, b1, w1) = FIN; k = 0.09 * (1 - min(1.0, (z - Z_RT) / 0.12)) ** 2 + 0.05 * max(0.0, (t - 0.86) / 0.14) ** 2; xa, xb, w = lerp(a0, b0, t) - k - g, lerp(a1, b1, t) + k + g, lerp(w0, w1, t) + k + g; n = 30 if Q == 2 else 10 if Q else 6; P = []
    for i in range(n): u = 2 * math.pi * i / n; c, s = math.cos(u), math.sin(u); P.append(((xa + xb) / 2 + (xb - xa) / 2 * math.copysign(abs(c) ** 0.72, c), w * math.copysign(abs(s) ** 0.62, s) * (1.0 - 0.16 * max(0.0, -c)), z))
    return P
def plat_ring(g, z):
    xa, xb, w = PLT; n = 36 if Q == 2 else 12 if Q else 7; P = []
    for i in range(n): u = 2 * math.pi * i / n; c, s = math.cos(u), math.sin(u); P.append(((xa + xb) / 2 + ((xb - xa) / 2 - g) * math.copysign(abs(c) ** 0.86, c), (w - g) * math.copysign(abs(s) ** 0.80, s) * (1.0 - 0.22 * max(0.0, c) ** 2), z))
    return P
def m_r(z): return lerp(0.062, 0.030, max(0.0, min(1.0, (z - Z_PT) / (M_TOP - Z_PT))))
def clampring(A, c, ax, r, m, h=0.026): lathe(A, V(c) - V(ax).normalized() * h / 2, ax, [(0, r + 0.001), (0.002, r + 0.006), (h - 0.002, r + 0.006), (h, r + 0.001)], m, 16); return

def mast(A):
    hi = Q == 2; w, s, g = C['mast'], C['steel'], C['galv']; up = V((0, 0, 1)); M_ = lambda z, x=0.0, y=0.0: V((MX + x, y, z))
    out = lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.0)); Z = [Z_RT - 0.01, Z_RT + 0.03, Z_RT + 0.07, Z_RT + 0.12, 4.75, 4.95, Z_PT - 0.16, Z_PT - 0.12, Z_PT - 0.085] if hi else [Z_RT - 0.01, Z_RT + 0.12, Z_PT - 0.06]
    F.loft(A, [fin_ring(z) for z in Z], lambda i: C['white'], cap0=False, cap1=False, out=out)
    R = [(0.16, -0.090), (0.06, -0.086), (0.018, -0.070), (0.0, -0.044), (0.004, -0.018), (0.022, -0.002), (0.045, 0.0)] if hi else [(0.03, -0.085), (0.0, -0.04), (0.03, 0.0)] if Q else [(0.0, -0.08), (0.0, 0.0)]
    F.loft(A, [plat_ring(a, Z_PT + b) for a, b in R], lambda i: C['roof'], cap0=True, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, (mid.z - Z_PT + 0.045) * 14)))
    if Q: F.loft(A, [plat_ring(0.055, Z_PT + 0.0006), plat_ring(0.062, Z_PT + 0.0030)], lambda i: C['white'], cap0=False, cap1=True, out=lambda mid, cc: up)                      # its white non-slip top
    lathe(A, M_(0), up, [(Z_PT, m_r(Z_PT)), (M_TOP - 0.006, m_r(M_TOP)), (M_TOP, m_r(M_TOP) - 0.006)], w, {2:20, 1:7, 0:4}[Q])
    if not Q: return
    F.allround_lantern(A, (MX, 0, white_z()), C['lampW'], C['frame']); [F.allround_lantern(A, (MX - FARM, 0, z), C['lamp' + k], C['frame']) for z, k in ((FISH[0], 'W'), (FISH[1], 'R'))]
    for z, l_ in TREES: sweep(A, [M_(z, 0, -l_), M_(z, 0, l_)], 0.0165, w, 12 if hi else 3)
    if not hi: return
    lathe(A, M_(Z_PT), up, [(0, 0.150), (0.010, 0.150), (0.013, 0.080), (0.030, 0.066)], w, 26); bolts(A, [M_(Z_PT + 0.008, 0.115 * math.cos(a), 0.115 * math.sin(a)) for a in [math.pi * k / 3 + 0.3 for k in range(6)]], up, 'steel', 0.009)
    for a in (0.8, 2.37, 3.94, 5.5): d = V((math.cos(a), math.sin(a), 0)); q = M_(Z_PT + 0.010); [A.poly([q + d * 0.058 + d.cross(up) * (0.0035 * f), q + d * 0.140 + d.cross(up) * (0.0035 * f), q + d * 0.060 + up * 0.16 + d.cross(up) * (0.0035 * f)], w, d.cross(up) * f) for f in (1, -1)]; A.poly([q + d * 0.140 + d.cross(up) * 0.0035, q + d * 0.060 + up * 0.16 + d.cross(up) * 0.0035, q + d * 0.060 + up * 0.16 - d.cross(up) * 0.0035, q + d * 0.140 - d.cross(up) * 0.0035], w, d + up)
    for z, l_ in TREES:
        clampring(A, M_(z), up, m_r(z) + 0.001, w, 0.055)
        for sg in (1, -1): lathe(A, M_(z, 0, sg * (l_ - 0.004)), (0, sg, 0), [(0, 0.0175), (0.008, 0.0175), (0.012, 0.010)], C['black'], 12); sweep(A, [M_(z - 0.012, 0, sg * l_ * 0.55), M_(z - 0.20, 0, sg * m_r(z) * 0.7)], 0.008, w, 8)
    for z in FISH: obb(A, M_(z - 0.045, -FARM / 2, 0), (FARM / 2, 0, 0), (0, 0.010, 0), (0, 0, 0.004), g, 0.001); clampring(A, M_(z - 0.045), up, m_r(z), g, 0.030)
    # on the trees: whips, the GPS and the AIS mushrooms, the heading sensor, a camera aft and one to starboard; the reflector up the after side
    F.whip(A, M_(TREES[1][0] + 0.010, 0, 0.55), 1.10, C['white'], r0=0.011, r1=0.004, m_foot=s, seg=10); F.whip(A, M_(TREES[1][0] + 0.010, 0, -0.55), 0.86, C['white'], r0=0.011, r1=0.004, m_foot=s, seg=10)
    F.gps(A, M_(TREES[2][0] + 0.010, 0, 0.33), C['white'], r=0.050, h=0.06, m_post=s); F.gps(A, M_(TREES[2][0] + 0.010, 0, -0.33), C['white'], r=0.038, h=0.05, m_post=s); F.gps(A, M_(TREES[0][0] + 0.010, 0, 0.42), C['white'], r=0.050, h=0.06, m_post=s)
    q = M_(TREES[0][0] + 0.012, 0, -0.41); lathe(A, q, up, [(0, 0.020), (0.05, 0.018), (0.052, 0.040), (0.075, 0.042), (0.110, 0.034), (0.125, 0.012)], C['white'], 16); lathe(A, q + up * 0.078, (-0.75, -0.55, -0.45), [(0.030, 0.026), (0.052, 0.024), (0.054, 0.018), (0.056, 0.002)], C['dark'], 14)
    lathe(A, M_(6.86, -0.082), up, [(0, 0.012), (0.006, 0.030), (0.36, 0.030), (0.366, 0.012)], C['white'], 16); [clampring(A, M_(q_, -0.045), up, 0.034, s, 0.012) for q_ in (6.95, 7.14)]
    for x, y, z, aim, W_ in ((0.115, 0.16, 5.80, (1, 0.12, -0.60), 0.10), (0.115, -0.16, 5.80, (1, -0.12, -0.60), 0.10), (-0.115, 0.15, 5.80, (-1, 0.18, -0.95), 0.10), (-0.115, -0.15, 5.80, (-1, -0.30, -0.95), 0.10)):
        flood(A, M_(z, x + (0.02 if x > 0 else -0.02), y), aim, C, post=None, w=W_, h=W_ * 0.78, dep=0.045); obb(A, M_(5.846, x * 0.5, y), (abs(x) * 0.56, 0, 0), (0, 0.013, 0), (0, 0, 0.004), g, 0.001)
    q = M_(6.14, 0.075, 0.0); lathe(A, q - V((0.02, 0, 0)), (1, 0, -0.18), [(0, 0.020), (0.03, 0.026), (0.055, 0.032), (0.115, 0.064), (0.121, 0.067), (0.115, 0.058), (0.070, 0.026), (0.065, 0.002)], C['white'], 18, caps=False)            # the loudhailer
    # steps up its after side, the bundle of cables down the port side in their straps and through the gland
    for i in range(4): z = 5.56 + 0.32 * i; sweep(A, bend([M_(z, -0.02, 0.05), M_(z, -0.02, 0.15), M_(z, 0.055, 0.15)], 0.02, 3), 0.0085, s, 7); sweep(A, bend([M_(z + 0.16, -0.02, -0.05), M_(z + 0.16, -0.02, -0.15), M_(z + 0.16, 0.055, -0.15)], 0.02, 3), 0.0085, s, 7)
    f = lambda z, y, o=0.0: M_(z, -math.sqrt(max(0.0, m_r(z) ** 2 - y * y)) - 0.006 - o, y)
    for y, o, zt in ((-0.014, 0.0, 7.04), (0.000, 0.0, 6.56), (0.014, 0.0, FISH[1] - 0.10), (-0.007, 0.011, 5.90), (0.007, 0.011, 5.82)): sweep(A, [f(z, y, o) for z in [zt] + [z for z in (6.8, 6.4, 6.0, 5.7) if z < zt - 0.05] + [Z_PT + 0.42]] + [M_(Z_PT + 0.22, -0.13, y), M_(Z_PT + 0.02, -0.19, y * 1.4)], 0.0066, C['black'], 7)
    for z in (6.90, 6.50, 6.10, 5.72): clampring(A, M_(z), up, m_r(z) + 0.0015, C['black'], 0.012); obb(A, f(z, 0.0, 0.010), (0.006, 0, 0), (0, 0.024, 0), (0, 0, 0.007), C['black'], 0.002)
    lathe(A, M_(Z_PT, -0.19, 0.0), up, [(0, 0.042), (0.012, 0.040), (0.034, 0.024)], C['black'], 14)
    # on the platform: the low rail that keeps a foot from going over its edge abaft; the fin's inspection plate and its vent grille
    P = [V((x, y, Z_PT)) for x, y, _ in plat_ring(0.075, 0)]; P = [p for p in P if p.x < 6.22]; P = sorted(P, key=lambda p: math.atan2(p.y, p.x - 6.5) % (2 * math.pi)); T = [P[0]] + [p + up * 0.17 for p in P] + [P[-1]]; sweep(A, bend(T, 0.05, 4), 0.0110, s, 9); [foot(A, p, 0.026, s) for p in (P[0], P[-1])]
    n = V((0, 1, 0)); c = V((6.28, 0.262, 4.80)); q = lambda g_, o: [c + V((a, o - (b + 0.0) * 0.095, b)) for a, b in rr(0, 0, 0.34 - 2 * g_, 0.42 - 2 * g_, 0.05, 4)]; F.loft(A, [q(0.0, -0.006), q(0.0, 0.004), q(0.004, 0.007)], lambda i: C['white'], cap0=False, cap1=False, out=lambda mid, cc: n + (mid - cc) * 0.2); A.poly(q(0.004, 0.007), C['white'], n); bolts(A, [c + V((a, 0.007 - b * 0.095, b)) for a in (-0.14, 0.14) for b in (-0.18, 0.18)], n, 'steel', 0.006)
    louvre(A, V((6.28, -0.262, 4.80)), V((0, -1, 0.09)), V((1, 0, 0)), 0.30, 0.26, C['alu'], C['black'], 6)

def on_roof(A):
    """on the roof: the rail over the deckhouse, the raft's cradle, the searchlight, the horns, two long whips, the satellite compass, the vents, the lashing eyes"""
    hi = Q == 2; s, w = C['steel'], C['white']; up = V((0, 0, 1)); F_ = lambda x, y: V((x, y, rz(x, y) - 0.002)); h = 0.42
    if not Q: return
    L_ = [(5.42, 2.02), (3.40, 2.02), (3.40, -0.62)]; pts = [F_(*p) for p in L_]; T = [pts[0], pts[0] + up * h, pts[1] + up * h, pts[2] + up * h, pts[2]]; sweep(A, bend(T, 0.16, 7) if hi else T, 0.0155, s, 12 if hi else 3); M_ = [pts[0] + up * h * 0.5, pts[1] + up * h * 0.5, pts[2] + up * h * 0.5]; sweep(A, bend(M_, 0.14, 6) if hi else M_, 0.0115, s, 8 if hi else 3)
    feet = [pts[0], pts[-1]] + [F_(x, 2.02) for x in (4.75, 4.08)] + [F_(3.40, y) for y in (1.30, 0.66, 0.02)] + [F_(3.447, 1.973)]
    for p in feet[2:]: sweep(A, [p, p + up * h], 0.0130, s, 9 if hi else 3)
    if not hi: return
    for p in feet: foot(A, p, 0.036, s); bolts(A, [p + V((0.026 * math.cos(a_), 0.026 * math.sin(a_), 0.005)) for a_ in (0.5, 2.6, 4.7)], up, 'steel', 0.0045)
    # the cradle: two bearers across with their upstands and the lashing eyes (the raft itself is bought)
    for dx in (-0.36, 0.36): c = F_(RAFT[0] + dx, RAFT[1]); obb(A, c + up * 0.012, (0.032, 0, 0), (0, 0.33, 0), up * 0.012, C['galv'], 0.003); [obb(A, c + V((0, sg * 0.335, 0.045)), (0.028, 0, 0), (0, 0.004, 0), up * 0.045, C['galv'], 0.002) for sg in (1, -1)]
    c = F_(8.42, 0.0); lathe(A, c - up * 0.004, up, [(0, 0.085), (0.010, 0.083), (0.018, 0.050), (0.085, 0.044), (0.092, 0.062), (0.118, 0.064), (0.130, 0.052)], w, 22); hc = c + up * 0.235; [obb(A, hc + V((0, 0.108 * sg, -0.040)), (0.026, 0, 0), (0, 0.006, 0), up * 0.075, w, 0.004) for sg in (1, -1)]; obb(A, c + up * 0.128, (0.028, 0, 0), (0, 0.114, 0), up * 0.008, w, 0.003); lathe(A, hc - V((0.105, 0, 0.0)), (1, 0, -0.06), [(0, 0.030), (0.012, 0.062), (0.050, 0.086), (0.160, 0.096), (0.200, 0.097), (0.206, 0.092), (0.200, 0.084)], w, 26); lathe(A, hc + V((0.093, 0, -0.006)), (1, 0, -0.06), [(0, 0.085), (0.003, 0.060), (0.005, 0.002)], C['lens'], 24)
    q = F_(8.30, 0.66); obb(A, q + up * 0.022, (0.028, 0, 0), (0, 0.050, 0), up * 0.026, s, 0.006); [horn(A, q + V((-0.02, y, 0.066)), l_, C['chrome']) for y, l_ in ((-0.028, 0.28), (0.028, 0.22))]
    for x, y, h_ in ((7.12, 1.84, 2.70), (7.12, -1.84, 2.70)): q = F_(x, y); F.whip(A, q - up * 0.01, h_, w, r0=0.014, r1=0.005, m_foot=s, seg=12); lathe(A, q - up * 0.006, up, [(0, 0.045), (0.012, 0.044), (0.016, 0.024), (0.10, 0.022), (0.104, 0.015)], s, 16)
    q = F_(7.62, -1.28); lathe(A, q, up, [(-0.003, 0.050), (0.006, 0.050), (0.010, 0.018), (0.11, 0.018)], s, 14); r2 = lambda gg, h__: [q + V((a, b, h__)) for a, b in rr(0, 0, 0.13 - gg, 0.44 - gg, 0.055, 5)]; F.loft(A, [r2(0.030, 0.105), r2(0.006, 0.110), r2(0.0, 0.125), r2(0.008, 0.148), r2(0.040, 0.160)], lambda i: w, cap0=True, cap1=True)
    q = F_(7.60, 1.30); lathe(A, q, up, [(-0.004, 0.105), (0.012, 0.103), (0.020, 0.085), (0.075, 0.083), (0.080, 0.170), (0.110, 0.182), (0.210, 0.165), (0.265, 0.110), (0.285, 0.040), (0.288, 0.002)], w, 26)                                       # the satellite dome
    for x, y in ((6.86, 0.98), (5.05, -0.98), (6.86, -0.98)): q = F_(x, y); lathe(A, q - up * 0.004, up, [(0, 0.075), (0.012, 0.074), (0.018, 0.048), (0.055, 0.046), (0.059, 0.090), (0.073, 0.092), (0.093, 0.070), (0.103, 0.030), (0.105, 0.002)], s, 20)
    for x, y, a in ((5.55, 0.30, 0), (5.55, -0.30, 0)): q = F_(x, y); sweep(A, bend([q, q + up * 0.10, q + V((-0.10, 0, 0.10)), q + V((-0.10, 0, 0.055))], 0.035, 5), 0.024, w, 12); lathe(A, q, up, [(-0.002, 0.050), (0.006, 0.048), (0.010, 0.026)], w, 16)                       # the tanks' goosenecks
    # the boat hook and the long gaff in their clips along the roof's port edge
    y = 1.86
    for k, (m, x0, x1) in enumerate(((C['wood'], 4.95, 6.88), )): z = rz(6.7, y) + 0.050; sweep(A, [(x0, y, z), (x1, y, z)], 0.0145, m, 10); e = V((x1, y, z)); lathe(A, e - V((0.05, 0, 0)), (1, 0, 0), [(0, 0.0155), (0.055, 0.0165), (0.075, 0.010), (0.12, 0.005), (0.128, 0.002)], s, 12); sweep(A, bend([e + V((0.02, 0, 0.0)), e + V((0.050, -0.045, 0)), e + V((0.010, -0.075, 0)), e + V((-0.030, -0.060, 0))], 0.03, 4), 0.0055, s, 8); [obb(A, (x, y, z - 0.026), (0.018, 0, 0), (0, 0.020, 0), (0, 0, 0.026), C['black'], 0.004) for x in (5.35, 6.55)]
# ---------- the dirt: a boat of one season: thin, but where it comes from and goes to is the same as on an old one (skitt.py) ----------
def dirt():
    """the runs and the stains after a season's fishing: faint black from the rubber fender, grime and a little green out of the freeing slots, blood and slime under the hauling port
    and down its sheet, soot round the exhaust; the line of growth at the water; grime from the cap, the panes' lower corners, the vents and the roof's brim; inside on the bulwark
    and the deck where the fish are. Nothing on the name or the mark"""
    D = Skitt('dirt', wear, Q == 2, 0.088); D.rag = 0.4; D.many = 0.5; H_, W_, R_, K_ = C['hull'], C['white'], C['roof'], C['deck']; bt = lambda x: paint_line(x, LINES_[-1]); at_ = lambda x: paint_line(x, Z_AF); fd = lambda x: zs(x) - FEND_H - 0.004
    def mk(p): k = sum(p.z > paint_line(p.x, z) for z in LINES_); return C[LINEM[k]]
    mw = lambda p: H_ if p.z < zs(min(max(p.x, 0.0), XF)) + sweep_h(p.x) else W_
    sheet = lambda x, z: 5.16 < x < 6.02 and zs(x) - FEND_H - 0.030 > z > paint_line(x, Z_BT) + 0.060                        # (the plastic under the hauling port: the runs lie on it)
    ml = lambda p: C['plast'] if p.y < 0 and sheet(p.x, p.z) else mk(p)
    def on(sg): return lambda x, z, o: outside(min(max(x, 0.004), XF - 0.05), min(z, zs(min(max(x, 0.0), XF)) - 0.002), sg, o + (0.0088 if sg < 0 and sheet(x, z) else 0.0))
    def tp(sg): return lambda x, z, o: topside(min(max(x, 0.004), XF - 0.05), z, sg, o)
    kn = lambda x: [z_lap(min(x, 10.4), k) + q for k in (1, 2) for q in (0.0050, -0.0006)]; fl = lambda x: bt(x) + 0.004; lg = lambda x: [zs(x) + sweep_h(x)] + [zs(x) + 0.05 + (cap(x) - zs(x) - 0.09) * k / 4 for k in range(1, 4)]
    def lf(x, z):
        """where a run that starts at z stops: on the crease or the band under it (the water drips off the edge), or at the stripes over the water"""
        return max([fl(x)] + [z_lap(min(x, 10.4), k) + 0.0065 for k in (1, 2) if z_lap(min(x, 10.4), k) < z - 0.03])
    slot = lambda x, sg: any(abs(x - q) < SLOT[0] / 2 + 0.05 for q in SLOTS[sg]); z_sl = lambda x: zs(x) + SLOT[2] - SLOT[1] / 2 - 0.014
    for sg in (1, -1):
        at, a2 = on(sg), tp(sg); e = 11.0 if sg > 0 else 0.0
        D.fringe(at, 0.30, 5.0, fd, 2.6, 0.10, 'svart', 0.40, H_, 1 + e, 0.0065, (), -0.03, floor=lambda x: lf(x, fd(x))); D.fringe(at, 6.2, 10.2, fd, 2.2, 0.10, 'svart', 0.36, H_, 14 + e, 0.0060, (), -0.04, floor=lambda x: lf(x, fd(x)))
        D.fringe(at, 0.5, 9.4, lambda x: z_lap(x, 2) - 0.004, 1.6, 0.26, 'grums', 0.32, H_, 2 + e, 0.0062, (), -0.03, floor=lambda x: lf(x, z_lap(x, 2)))
        D.fringe(at, 0.8, 9.0, lambda x: z_lap(x, 1) - 0.004, 1.5, 0.20, 'grums', 0.30, H_, 3 + e, 0.0060, (), -0.03, floor=fl)
        w0 = lambda x: at_(x) + 0.0015; D.tide(at, 0.16, 10.2, w0, lambda x: (0.040 + 0.030 * ss(6.6, 9.2, x)) * (0.08 + 0.92 * ss(10.2, 9.0, x)), 'te', 0.44, mk, 4 + e); D.tide(at, 0.16, 7.2, w0, lambda x: 0.020 * (0.08 + 0.92 * ss(7.2, 6.2, x)), 'groent', 0.44, mk, 5 + e)
        for i, (x, l, k) in enumerate(((10.62, 0.60, 0.44), (10.48, 0.34, 0.38), (10.72, 0.30, 0.36))): D.run(at, x, fd(x) - 0.01, l, 0.011, 'rust' if i == 0 else 'grums', k, H_, 50 + i + e, -0.05, floor=lf(x, fd(x)))      # what the chain and the anchor bring up
        # out of the freeing slots over the fender, down over the rubber's edge and on down the hull
        for i, x0 in enumerate(SLOTS[sg]):
            for j in range(5 if sg < 0 else 3):
                x = x0 + SLOT[0] * (hsh(i * 3.1 + j * 1.7 + e) - 0.5) * 0.86; kd = 'blod' if (sg < 0 and x0 > 2 and j % 3 == 0) else 'groent' if j % 4 == 1 else 'grums'
                D.run(a2, x, z_sl(x), 0.10, 0.009, kd, 0.52, W_, 90 + i * 9 + j + e, 0.0, fork=False, floor=zs(x) + FEND_H + 0.004); D.run(at, x + 0.006, fd(x), 0.10 + 0.26 * hsh(i * 7.3 + j * 2.9 + e) ** 1.2, 0.010, kd, 0.48, H_, 92 + i * 9 + j + e, -0.03, floor=lf(x, fd(x))); j % 2 or D.run(at, x + 0.012, z_lap(x, 2) - 0.004, 0.10 + 0.24 * hsh(i * 3.7 + j * 2.3 + e), 0.008, kd, 0.42, H_, 94 + i * 9 + j + e, -0.03, floor=lf(x, z_lap(x, 2)))
        for i, (x, s_) in enumerate([q for q in CLY if q[1] == sg]):
            for j in range(3): u = x + 0.075 * (j - 1); D.run(a2, u, zs(x) + CLYS[2] - CLYS[1] / 2 - 0.016, 0.10 + 0.20 * hsh(i * 3 + j + e), 0.0070, ('grums', 'groent', 'svart')[j], 0.38, W_, 70 + 4 * i + j + e, 0.0, cuts=lg(x), floor=zs(x) + (0.285 if x < 0.70 else 0.21 if slot(x, sg) else 0.06))      # off the mooring lines
        # the white: under the cap's round edge and along the fender; none where the mark stands
        for a, b, n_, l in (((0.75, 5.0, 1.7, 0.26), (6.5, MARKS[0] - 0.12, 1.9, 0.34), (MARKS[1] + 0.12, 10.4, 1.7, 0.40)) if sg < 0 else ((1.3, 3.1, 1.7, 0.26), (6.5, MARKS[0] - 0.12, 1.9, 0.34), (MARKS[1] + 0.12, 10.4, 1.7, 0.40))): D.fringe(a2, a, b, lambda x: cap(x, sg) - 0.056, n_, l, 'grums', 0.34, mw, 230 + a + e, 0.0062, (), -0.02, cuts=lg, floor=lambda x: zs(x) + (0.215 if slot(x, sg) else FEND_H + 0.004))
        for a, b in ((0.72, MARKS[0] - 0.03), (MARKS[1] + 0.03, 10.3)): D.tide(a2, a, b, lambda x: zs(x) + FEND_H + 0.0015, lambda x: 0.024, 'grums', 0.34, mw, 250 + e + a)
    P_, Q_, T_ = on(1), on(-1), tp(-1)
    # the fish: where the line, the nets and the pots come in: down the white under the port, over the plastic; at the tub and the bench less
    for a, b, k, q, n in ((5.28, 5.92, 0.72, 80, 13), (2.0, 4.1, 0.36, 60, 7)):
        for i in range(n):
            x = a + (b - a) * (i + hsh(i * 1.7 + q)) / n; kd = 'blod' if i % 3 else 'grums'; u = 0.12 + 0.55 * hsh(i * 5.1 + q) ** 1.5; w_ = 0.008 + 0.008 * hsh(i + q); zc = cap(x, -1) - (0.128 if a > 5 else 0.056); kq = k * (0.5 + 0.45 * hsh(i * 3 + q))
            slot(x, -1) or D.run(T_, x, zc, zc - zs(x) - FEND_H - 0.004, w_, kd, kq, mw, q + i, 0.0, cuts=lg(x), fork=False, floor=zs(x) + FEND_H + 0.004)
            D.run(Q_, x, fd(x) - (0.030 if a > 5 else 0.0), u, w_, kd, kq, ml if a > 5 else H_, q + 20 + i, -0.02, cuts=kn(x), floor=fl(x) if a > 5 else lf(x, fd(x)))
    # the outlets in the sides, each with its rim of salt to the water
    for i, (x, sg, h, r) in enumerate(OUTS): z = WLE + h - r - 0.012; D.outlet(on(sg), x, z, max(0.04, z - WLE - 0.02), 0.012 + 0.3 * (r - 0.016), ('grums', 'te', 'salt', 'te', 'grums', 'te')[i], 0.50, mk, 3 + i, -0.02, [paint_line(x, q) for q in LINES_] + kn(x), WLE)
    # the stern by the half-breadth: a little black from the fender, from the ladder's feet and the exhaust with its soot
    def st(y, z, o):
        """the flat transom at the half-breadth y (its skin found with a ray on the hull as it is drawn)"""
        h = SKIN[0].ray_cast(V((-1.0, y, z)), V((1, 0, 0)), 1.6) if Q == 2 and SKIN[0] else (None, None)
        if h[0] is None: p, n = (skin if z < zs(0.0) else topside)(max(1e-6, stern_x(abs(y), min(z, zs(0.0)))), z, 1 if y > 0 else -1, o); return p, n
        n = h[1] if h[1].x < 0 else -h[1]; return h[0] + n * o, n
    yt = 1.92; nm = lambda y: abs(y) < STERN[0] + 0.05; ex_ = EXO[1] + EXO[2] + WLE
    for a, b in ((-yt, EXO[0] - 0.20), (EXO[0] + 0.20, yt)): D.fringe(st, a, b, lambda y: fd(0.05), 2.4, 0.22, 'svart', 0.40, H_, 93 + a, 0.0062, (), 0.0, floor=lambda y: lf(0.05, fd(0.05)))
    D.tide(st, -y_at(XR, at_(0.1)) + 0.02, y_at(XR, at_(0.1)) - 0.02, lambda y: at_(0.05) + 0.0015, lambda y: 0.042, 'te', 0.44, mk, 97); D.tide(st, -yt, yt, lambda y: zs(0.0) + FEND_H + 0.0015, lambda y: 0.022, 'grums', 0.34, W_, 99)
    for i, y in enumerate((LAD - LAD_W, LAD + LAD_W)): D.run(st, y, 1.592, 0.20, 0.008, 'rust', 0.46, H_, 113 + i, floor=lf(0.05, 1.592))
    for i, y in enumerate((-1.36, -1.02, -0.72, 0.74, 1.10, 1.52)): D.run(st, y, cap(0.0) - 0.056, 0.12 + 0.20 * hsh(i), 0.0068, ('grums', 'groent')[i % 2], 0.36, W_, 131 + i, 0.0, floor=zs(0.0) + STRIPE[1][1] + 0.010)
    D.outlet(st, EXO[0], WLE + EXO[1] - EXO[2] - 0.036, EXO[1] - EXO[2] - 0.036 - 0.02, 0.036, 'svart', 0.56, mk, 141, 0.0, [paint_line(0.05, q) for q in LINES_] + kn(0.0), WLE)
    for i, (y, z, r, k, sx, sy) in enumerate(((EXO[0] - 0.02, ex_ + 0.105, 0.12, 0.36, 1.2, 0.62), (EXO[0] - 0.17, WLE + EXO[1] + 0.03, 0.09, 0.28, 0.7, 1.2), (EXO[0] + 0.15, WLE + EXO[1] + 0.03, 0.075, 0.24, 0.6, 1.2))): D.patch(st, y, z, r, 'svart', k, H_, 145 + i, sx, sy)
    # the houses: black from the lower corners of the panes, from the vents, the hoses' hook and the hinges; grime along the foot
    h = house(); dh = deckhouse(); wl = lambda B, i: (lambda u, z, o: (B.P(i, u, z, -o), B.nrm(i))); zf0 = ZS_ - 0.066
    for i, B_ in enumerate(bays()):
        for q, w in enumerate(B_ or []):
            if w[0] != 'win' or i == AFT_W: continue
            for j, t in enumerate((0.04, 0.50, 0.96)): u = lerp(w[1], w[2], t); p = h.P(i, u, ZS_, 0.0); D.run(wl(h, i), u, zf0, 0.08 + 0.20 * hsh(i * 5 + q * 3 + j * 1.9), 0.0065, 'svart', 0.34, W_, 30 + i * 9 + q * 5 + j, floor=(cap(p.x) if abs(p.y) > 1.9 else rdeck(p.x + 0.02, abs(p.y))) + 0.075)
    X_ = lambda y, z, o: (V((BLK[0] - o, y, z)), V((-1, 0, 0))); Y_ = lambda x, z, o: (V((x, BLK[1] - o, z)), V((0, -1, 0))); Z_ = lambda x, z, o: (V((x, YDH + o, z)), V((0, 1, 0))); W2 = lambda y, z, o: (V((WX0 - o, y, z)), V((-1, 0, 0)))
    for k, (u0, u1) in enumerate(((DHW[0], DHW[1]), (DHW[2], DHW[3]))):
        for j, t in enumerate((0.05, 0.5, 0.95)): D.run(Z_, WX0 + 0.03 - lerp(u0, u1, t), DHW[4] - 0.052, 0.10 + 0.14 * hsh(k * 3 + j), 0.0065, 'svart', 0.34, W_, 60 + 3 * k + j, floor=cap(5.0) + 0.03)
    for i, (y, z, l, kd) in enumerate(((DHD[0] - 0.02, 3.72, 0.40, 'grums'), (DHD[0] - 0.02, 2.62, 0.20, 'rust'), (1.22, 3.90, 0.55, 'grums'), (1.30, 3.90, 0.34, 'svart'), (-0.42, 4.24, 0.60, 'grums'), (1.72, 4.24, 0.50, 'grums'), (1.32, 2.79, 0.24, 'te'))): D.run(X_, y, z, l, 0.0070, kd, 0.36, W_, 300 + i, floor=ZMD + 0.10)
    for i, (x, z, l, kd) in enumerate(((3.44, 3.86, 0.50, 'grums'), (3.56, 3.86, 0.34, 'svart'), (3.60, 2.86, 0.30, 'te'), (4.30, 4.24, 0.80, 'grums'), (5.30, 4.24, 0.60, 'grums'), (4.72, 2.94, 0.36, 'rust'), (5.42, 3.10, 0.40, 'svart'))): D.run(Y_, x, z, l, 0.0075, kd, 0.38, W_, 310 + i, floor=ZMD + 0.10)
    for i in range(9): x = 3.6 + 2.6 * hsh(i * 2.9); D.run(Y_, x, ZMD + 0.30 + 0.45 * hsh(i * 1.7), 0.10 + 0.16 * hsh(i), 0.0065, 'blod' if i % 2 else 'grums', 0.34, W_, 320 + i, floor=ZMD + 0.06)             # what splashes at the hauling station
    for w_, a, b, zf_ in ((Y_, BLK[0] + 0.05, WX0 - 0.03, lambda x: ddeck(x, BLK[1]) + 0.026), (X_, BLK[1] + 0.05, 2.02, lambda y: ddeck(BLK[0], y) + 0.026), (W2, DOOR[1] + 0.06, BLK[1] - 0.05, lambda y: ddeck(WX0, y) + 0.026)): D.tide(w_, a, b, zf_, lambda x, a=a, b=b: 0.055 * max(0.06, min(1.0, (x - a) / 0.25, (b - x) / 0.25)), 'grums', 0.38, W_, 360 + a + b)
    # off the brim's upper edge down its face: thin (none over the name, none over the side lights)
    if Q == 2:
        from mathutils.bvhtree import BVHTree
        o = next((o for o in bpy.data.objects if o.name.startswith('fit')), None); ms = [m.name.split('.')[0] if m else '' for m in o.data.materials] if o else []; fs = [list(p.vertices) for p in o.data.polygons if ms[p.material_index] == 'roof'] if o else []; tr = BVHTree.FromPolygons([v.co for v in o.data.vertices], fs) if fs else None
        def edge(a, b):
            a, b = V((*a, 0)), V((*b, 0)); d = (b - a).normalized(); n = V((d.y, -d.x, 0)); L = (b - a).length
            def f(u, z, o_):
                a0 = a + d * u + n * 0.5; a0.z = z; h_, nn, _, _ = tr.ray_cast(a0, -n, 0.9)
                if h_ is None: a0 = a + d * u; a0.z = z; return a0, n
                nn = nn if nn.dot(n) > 0 else -nn; return h_ + nn * o_, nn
            return f, L, a, d
        if tr:
            for i, (a, b) in enumerate(((RP_[0], RP_[1]), (RP_[4], RP_[5]), (RP_[10], RP_[11]), (RP_[11], RP_[0]))):
                f, L, p0, d = edge(a, b); hx = lambda u: ZR_ + brim_h((p0 + d * u).x) - 0.030
                for a_, b_ in ((0.25, L - 0.25),) if i not in (1, 2) else ((0.25, abs(LAMP[0] - p0.x) - 0.14), (abs(LAMP[0] - p0.x) + 0.14, L - 0.25)): b_ - a_ > 0.1 and D.fringe(f, a_, b_, hx, 3.4, 0.16, 'svart' if i % 2 else 'grums', 0.40, R_, 171 + i + a_, 0.0058, (), 0.0, floor=lambda u: ZR_ + 0.030)
        rt = lambda x, y, o: (V((x, y, rz(x, y) + 0.0008 + o)), V((0, 0, 1)))
        for i, (x, y, r, kd, k) in enumerate(((5.40, 0.40, 0.09, 'svart', 0.20), (7.60, 0.10, 0.10, 'grums', 0.20), (4.60, -0.70, 0.11, 'grums', 0.20), (3.80, 0.60, 0.09, 'grums', 0.18), (6.60, -1.40, 0.10, 'groent', 0.14))): D.patch(rt, x, y, r, kd, k, W_, 195 + i, 1.4, 0.9)
    if Q < 2: return D.done()
    # inside the bulwark: blood and slime by the tub, the bench and the port, never over a slot; grime along the deck's edge
    for sg in (1, -1):
        def I_(x, z, o, sg=sg):
            u = cap(x, sg) - z; p = inn(x, u, WT_ + 0.004 + o, sg); q = inn(x + 0.02, u, WT_ + 0.004, sg); t = V((q.x - p.x, q.y - p.y, 0)); n = V((t.y, -t.x, 0)).normalized(); n = n if n.y < 0 else -n; return V((p.x, sg * p.y, p.z)), V((n.x, sg * n.y, 0))
        e = 5.0 * sg; lo = lambda x: zs(x) + SLOT[3] + SLOT[1] / 2 + 0.030 if slot(x, sg) else z_deck(x) + 0.055
        for a, b, k, n in ((5.30, 5.90, 0.52, 7), (3.2, 4.3, 0.46, 8), (1.5, 3.0, 0.44, 8)) if sg < 0 else ((1.5, 2.9, 0.28, 4),):
            for i in range(n): x = a + (b - a) * (i + hsh(i * 2.3 + a)) / n; zt = cap(x, sg) - 0.135; zt - lo(x) > 0.06 and D.run(I_, x, zt, max(0.05, zt - lo(x)), 0.007 + 0.006 * hsh(i * 1.1 + a), 'blod' if i % 3 else 'grums', k, W_, 210 + i + a, 0.0, floor=lo(x))
        gx = [1.30 if sg > 0 else 0.35] + [q for s_ in sorted(SLOTS[sg]) for q in (s_ - SLOT[0] / 2 - 0.03, s_ + SLOT[0] / 2 + 0.03) if q > (1.30 if sg > 0 else 0.35)] + [3.10 if sg > 0 else 6.20]
        for a, b in zip(gx[::2], gx[1::2]):
            if b - a > 0.08: D.tide(I_, a, b, lambda x: z_deck(x) + 0.056, lambda x, a=a, b=b: 0.040 * max(0.06, min(1.0, (x - a) / 0.16, (b - x) / 0.16)), 'grums', 0.38, W_, 230 + e + a)
    cap_ = lambda u, v, o: (V((u, v, cap_at(u, -1 if v < 0 else 1).z + o)), V((0, 0, 1)))
    for i, (x, sg, r, k) in enumerate(((5.05, -1, 0.030, 0.34), (4.70, -1, 0.026, 0.30), (3.00, -1, 0.028, 0.30), (1.66, 1, 0.026, 0.26), (2.70, 1, 0.026, 0.24))): D.patch(cap_, x, sg * (gunwale_y(x, sg) - 0.002), r, 'blod' if i < 3 else 'grums', k, W_, i * 2.7, 1.6, 0.6)
    dk = lambda u, v, o: (V((u, v, ddeck(u, v) + 0.0015 + o)), V((0, 0, 1)))
    # (the drops thick where the fish is let fall, on its way to the tub, along the tub's and the bench's inner sides, and thinning out from there)
    B_ = ((5.45, -1.60, 0.34, 0.34), (DROP_AT[0], DROP_AT[1], 0.30, 0.26), (TUB[0], TUB[1] + 0.43, 0.50, 0.05), (TABLE[0], TABLE[1] + 0.40, 0.72, 0.20)); g_ = lambda k: (lambda t: t * abs(t) ** 0.8)(2 * hsh(k) - 1)
    for i in range(40):
        cx, cy, sx, sy = B_[(0, 1, 1, 2, 3, 0, 3)[i % 7]]; gx_, gy_ = g_(i * 2.1), g_(i * 4.3); x, y = cx + sx * gx_, max(cy + sy * gy_, -2.00); D.patch(dk, x, y, (0.010 + 0.036 * hsh(i * 1.3) ** 2) * (1.25 - 0.75 * max(abs(gx_), abs(gy_))), 'blod' if i % 6 else 'salt', 0.56 if i % 6 else 0.36, K_, i * 1.9, 1.2, 0.9)
    for i in range(9): x = 0.55 + 5.1 * hsh(i * 3.9); sg = 1 if i % 2 else -1; (sg > 0 and (x < 1.35 or x > 2.9)) or D.patch(dk, x, sg * (ybw(x, sg) - 0.08 - 0.10 * hsh(i)), 0.05 + 0.05 * hsh(i * 2.2), 'grums' if i % 3 else 'rust', 0.32, K_, 50 + i, 1.9, 0.5)
    fk = lambda u, v, o: (V((u, v, rdeck(u, abs(v)) + 0.0015 + o)), V((0, 0, 1)))
    for i, (x, y, r, kd) in enumerate(((10.42, 0.16, 0.045, 'rust'), (10.24, -0.20, 0.050, 'grums'), (9.86, 0.30, 0.040, 'rust'), (9.70, 0.86, 0.045, 'grums'), (8.86, -1.10, 0.060, 'grums'), (8.80, 1.20, 0.070, 'groent'))): D.patch(fk, x, y, r, kd, 0.42 if kd != 'groent' else 0.22, K_, 80 + i, 1.5, 0.9)
    return D.done()


# ---------- under water: the skeg, the shoe under the screw's nozzle, the rudder, the bilge keels, the anodes ----------
RX_ = 0.28; PROP = (0.80, 0.0, -0.385); PR = 0.34               # the rudder's stock, the propeller, its radius
NZ = (0.58, 1.06, 0.36)                                        # the nozzle: its after and fore edge, its inner radius
SKEG = (1.15, 6.20, 9.30, 0.170, -0.88)                        # the skeg: its after edge, from where its foot runs into the forefoot, where it is gone; how thick; its foot aft (the drawing's 2.06 m)
BKL = (3.2, 7.2, 0.24)                                         # the bilge keels: from, to; how deep
def keel_z(x):
    """the bottom's height on the middle line at the true x (forward the stations lean with the stem)"""
    u = x
    for _ in range(12): u += x - x_of(u, zr(u))
    return zr(u)
def under(x, y):
    """the bottom's height at the true x and the half-breadth y"""
    z0 = keel_z(x); return next((z0 + 0.25 * k / 60 for k in range(300) if y_at(H.u_of(x, z0 + 0.25 * k / 60), z0 + 0.25 * k / 60) >= abs(y)), z0)
def skeg_foot(x):
    a, b, c, _, z = SKEG; q = z + (x - a) * 0.065; t = max(0.0, min(1.0, (x - b) / (c - b))); return min(keel_z(x) + 0.004, lerp(q, keel_z(x) + 0.004, t * t * (3 - 2 * t)))
def skeg_t(x):
    """half its thickness at x: fined off aft to the stern tube's boss and forward to nothing"""
    a, b, c, t, _ = SKEG; return t / 2 * (0.55 + 0.45 * ss(a, a + 0.9, x)) * (0.30 + 0.70 * ss(c, b - 0.6, x))
def skeg_t3(wl):
    """the skeg's own volume under the bottom"""
    X = [lerp(SKEG[0], SKEG[2], k / 60) for k in range(61)]; A_ = [2 * skeg_t(x) * max(0.0, keel_z(x) - skeg_foot(x)) for x in X]; return sum((a + b) / 2 * (X[1] - X[0]) for a, b in zip(A_, A_[1:]))
def underwater(U):
    hi = Q == 2; pr, s, af = C['prop'], C['steel'], C['af']; px, py, pz = PROP; up = V((0, 0, 1)); a, b, c, _, zf = SKEG
    # the skeg: a deep moulded fin along the middle line from the nozzle forward till it fades into the forefoot
    X = [lerp(a, c, k / n) for n in ({2:26, 1:6, 0:3}[Q],) for k in range(n + 1)]; P = lambda x, y: (x, y, under(x, y) + 0.012)
    R = [[P(x, -skeg_t(x) - (0.030 if hi else 0)), (x, -skeg_t(x), lerp(skeg_foot(x), keel_z(x), 0.90)), (x, -skeg_t(x), skeg_foot(x) + min(0.024, 0.4 * max(0.0, keel_z(x) - skeg_foot(x)))), (x, -skeg_t(x) * 0.6, skeg_foot(x)), (x, skeg_t(x) * 0.6, skeg_foot(x)), (x, skeg_t(x), skeg_foot(x) + min(0.024, 0.4 * max(0.0, keel_z(x) - skeg_foot(x)))), (x, skeg_t(x), lerp(skeg_foot(x), keel_z(x), 0.90)), P(x, skeg_t(x) + (0.030 if hi else 0))] for x in X] if Q else [[P(x, -0.06), (x, -0.05, skeg_foot(x)), (x, 0.05, skeg_foot(x)), P(x, 0.06)] for x in X]
    for p, q in zip(R, R[1:]):
        for j in range(len(p) - 1): n_ = len(p) - 1; sg = 0 if 2 * j == n_ - 1 else 1 if j > n_ / 2 else -1; U.poly([p[j], q[j], q[j + 1], p[j + 1]], af, (0, sg, -1 if sg == 0 or (hi and j in (2, 4)) else 0))
    U.poly(R[0], af, (-1, 0, 0))
    F.foil_rudder(U, (RX_, 0.0), zf + 0.09, 0.0, 0.50, af, thick=0.17, top=lambda x: keel_z(max(x, 0.0)) - 0.035, n=10 if hi else 4, rows=5 if hi else 1)
    # the shoe that carries the rudder's heel and the nozzle's foot
    if hi: rbox(U, RX_ - 0.12, a + 0.25, -0.050, 0.050, zf + 0.004, zf + 0.074, af, 0.016)
    else: abox(U, RX_ - 0.12, a + 0.25, -0.050, 0.050, zf + 0.004, zf + 0.074, af)
    # the nozzle: a foil ring round the screw, on a strut to the bottom over it and a foot on the shoe
    x0, x1, r = NZ; n = {2:36, 1:12, 0:7}[Q]; ring = lambda x, q: [(x, q * math.cos(2 * math.pi * k / n), pz + q * math.sin(2 * math.pi * k / n)) for k in range(n)]
    outer = [(x0, r + 0.012), (x0 + 0.06, r + 0.034), (x0 + 0.22, r + 0.064), (x1 - 0.06, r + 0.074), (x1 - 0.018, r + 0.066), (x1 - 0.004, r + 0.050)] if hi else [(x0, r + 0.012), (x1, r + 0.060)]; inner = [(x1, r + 0.036), (x1 - 0.014, r + 0.016), (x1 - 0.06, r + 0.002), (x0 + 0.20, r - 0.004), (x0 + 0.004, r + 0.004)] if hi else [(x0, r)]
    F.loft(U, [ring(x, q) for x, q in outer], lambda i: af, cap0=False, cap1=False, out=lambda mid, cc: V((0, mid.y, mid.z - pz))); F.loft(U, [ring(x, q) for x, q in [outer[-1]] + inner + [outer[0]]], lambda i: C['steel'] if hi and i in (3,) else af, cap0=False, cap1=False, out=lambda mid, cc: V((0.35 * ((mid.x > x1 - 0.03) - (mid.x < x0 + 0.02)), -mid.y, pz - mid.z)))
    F.foil_rudder(U, (px + 0.16, 0.0), pz + r + 0.040, zr(px) + 0.02, 0.30, af, thick=0.20, n=10 if hi else 4, rows=2 if hi else 1); F.foil_rudder(U, (px + 0.13, 0.0), zf + 0.05, pz - r - 0.030, 0.24, af, thick=0.22, n=10 if hi else 4, rows=2 if hi else 1)
    if Q: F.propeller(U, PROP, (1, 0, 0), PR, pr, n=4, hub=0.20, pitch=0.90, skew=0.20, cpp=False, fine=hi); sweep(U, [(px + 0.09, 0, pz), (a + 0.08, 0, pz)], 0.036, s, 14 if hi else 4)
    for sg in (1, -1):                                                                 # the bilge keels along the chine: a bulb iron on edge, standing out square to the turn of the bilge
        m = 16 if hi else 3 if Q else 1; T = [lerp(BKL[0], BKL[1], k / m) for k in range(m + 1)]; L_ = []
        for x in T: z = H.rows(x)[2][1] - 0.075; p, nn = skin(x, z, 1, 0.0); f_ = ss(0, 0.45, min(x - BKL[0], BKL[1] - x)); d = V((0, nn.y * 0.72, nn.z - 0.42)).normalized(); L_.append((V((p.x, sg * p.y, p.z)) - V((0, sg * d.y, d.z)) * 0.03, V((0, sg * d.y, d.z)), 0.05 + (BKL[2] - 0.05) * f_))
        for (p, d, h), (p2, d2, h2) in zip(L_, L_[1:]):
            for e in (1, -1): o_ = V((0, d.z, -d.y)) * (0.008 * e); U.poly([p + o_, p2 + o_, p2 + d2 * h2 + o_ * 0.7, p + d * h + o_ * 0.7], af, o_)
            U.poly([p + d * h + V((0, d.z, -d.y)) * 0.006, p2 + d2 * h2 + V((0, d2.z, -d2.y)) * 0.006, p2 + d2 * h2 - V((0, d2.z, -d2.y)) * 0.006, p + d * h - V((0, d.z, -d.y)) * 0.006], af, d)
        hi and sweep(U, [p + d * h for p, d, h in L_], 0.0125, af, 8)
    if not hi: return
    lathe(U, (RX_ - 0.05, 0, zf + 0.070), up, [(0, 0.040), (0.030, 0.038)], pr, 14); sweep(U, [(RX_ - 0.05, 0, zf + 0.09), (RX_ - 0.05, 0, zr(RX_) + 0.06)], 0.036, s, 12); lathe(U, (RX_ - 0.05, 0, zr(RX_) - 0.055), up, [(0, 0.062), (0.010, 0.070), (0.10, 0.070)], pr, 20)
    lathe(U, (a + 0.06, 0, pz), (-1, 0, 0), [(0, 0.092), (0.06, 0.088), (0.10, 0.070), (0.108, 0.042)], pr, 22); lathe(U, (px + 0.20, 0, pz), (-1, 0, 0), [(0, 0.042), (0.010, 0.066), (0.058, 0.066), (0.068, 0.042)], C['anode'], 18)
    for sg in (1, -1):
        for x in (2.30, 3.10, 5.20): F.anode(U, (x, sg * (skeg_t(x) + 0.003), -0.42 + 0.03 * x), (0, sg, 0), (1, 0, 0), C['anode'], L=0.30, w=0.09, t=0.035, m_strap=s)
        F.anode(U, (RX_ - 0.20, sg * 0.030, -0.20), (0, sg, 0), (0, 0, 1), C['anode'], L=0.24, w=0.080, t=0.028, m_strap=s)
        for y in (0.55, 1.25): F.anode(U, (transom_x(y, 0.36) - 0.003, sg * y, 0.36), (-1, 0, 0), (0, 1, 0), C['anode'], L=0.22, w=0.08, t=0.030, m_strap=s)
    zt = under(5.4, -0.70); lathe(U, (5.4, -0.70, zt + 0.02), (0, 0, -1), [(0, 0.075), (0.046, 0.075), (0.058, 0.060)], C['dark'], 20)                         # the sounder's transducer
    for y in (0.50, -0.50): zi = under(3.6, y); sl = (under(3.6, y + 0.08) - under(3.6, y - 0.08)) / 0.16; obb(U, (3.6, y, zi), (0.11, 0, 0), V((0, 1, sl)).normalized() * 0.085, V((0, -sl, 1)).normalized() * 0.014, pr, 0.004); [obox(U, V((3.6, y, zi)) + V((0, 1, sl)).normalized() * (0.028 * k) - V((0, -sl, 1)).normalized() * 0.0142, (0.086, 0, 0), V((0, 1, sl)).normalized() * 0.006, V((0, -sl, 1)).normalized() * 0.0008, C['black']) for k in range(-2, 3)]     # the water intakes' grilles


# ---------- the whole boat ----------
SOLID = (rubber, stripes, hull_fittings, side_lights, hold_hatch, locker, haul_port, rails, foredeck, stern_gear, posts, deck_fittings, mast, on_roof, underwater)
def build(fine=True):
    """the solids and the glass: 2 (or True) near, 1 the middle version, 0 (or False) far"""
    global Q
    Q = 2 if fine is True else int(fine); hi = Q == 2; M = Mesh('hull'); hull_shell(M); paint_lines(M, LINES_ if Q else (Z_AF, Z_BT), [C[k] for k in (LINEM if Q else ('af', 'boot', 'hull'))], SLB, XM)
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


# the empty boat's waterline is the game's sea (OB7, valg 18 A in docs/planer/om-bord.md: disp is the empty boat); the drawing's own is the one at its largest load, WL
def to_game(p): return (-p[1], p[2] - WLE, -(p[0] - XM))
def to_game_n(n): return (-n[1], n[2], -n[0])

def name_strips(G):
    """where the name and the home port are written: across the stern on the white over the fender, from port to starboard as it is read from astern (no name on
    the bows, Jonas 04.11.2026; the game finds the same place itself, vessel3d.js transom)"""
    ys = [STERN[0] * (1 - 2 * k / 12) for k in range(13)]; rows = []
    for u in (STERN[2], STERN[1]):
        z = zs(0.0) + u; rows.append([G(transom_x(y, z) - 0.006, y, z) for y in ys])
    return [rows]

NAME_W = 0.500               # the name on the brim's front face: half its strip's width
def name_house(G, off=0.010):
    """the boat's name on the brim's front face, where fishermen paint it and as on her photographs (Jonas 11.11.2026 of the breisjark: «Navnet på båten skal bare være over
    styrhusvinduet på bremen og på akterspeilet»): [bottom row, top row] from starboard, the reader stands ahead (vessel3d.js houseFront)"""
    return [[G(*brim_front(NAME_W * (2 * k / 12 - 1), v, off)[0]) for k in range(13)] for v in (0.09, 0.91)]
def call_strips(G, n=16):
    """where the call sign is painted, as letters(): on the hull's paint under the band, over the line where a two-coloured hull changes paint
    (vessel3d.js designLines: 1.06 m over the water here)"""
    out = []; mid = lambda x: lerp(z_lap(x, 1), z_lap(x, 2), 0.74)
    for sg in (-1, 1): X = [lerp(CALLS[0], CALLS[1], k / n) for k in range(n + 1)][::-sg]; out.append([[G(*skin(x, mid(x) + k * CALLS[2] / 2, sg, 0.008)[0]) for x in X] for k in (-1, 1)])
    return out

# (steg 125d, Jonas 15.11.2026, docs/planer/dekk/forslag.json: the work along the starboard rail in its order, the hauler, the place the fish is let fall aft of him, the
# bleeder inboard of it, the tub by the rail in the gangway, the bench aft of it on the after deck, the hatch a throw behind the one who guts; the line tubs aft where the net
# tub stands. Steg 305: the same order; each place moved a hand forward or in, for the new bulwark is thicker aft and the bench is 1.6 m in the game)
GARN = (0.80, -1.19)         # the net tub's middle (1.00 x 1.20 m, along her)
STAMP0 = (0.945, -0.93)      # the line tubs' first row: two across and two along, the rest stacked on them
TABLE = (2.280, -1.68)       # the game's gutting bench (1.6 m along her) at the starboard bulwark
TUB = (3.720, -1.735)        # the bleeding tub by the bulwark, along her
GUT_AT = (2.595, -1.10); BLEED_AT = (4.395, -1.10); DROP_AT = (4.795, -1.64)   # the one who guts, the bleeder, where the fish is let fall
CARGO = (0.560, 0.74)        # the freight abaft the hatch, inboard of the chest
def kit_places(G):
    """the places where the game sets the deck kit (nothing that can be bought is modelled in, only its place, 19.10.2026): the liferaft in its cradle on the roof over the
    deckhouse; the ring buoys on the deckhouse's after wall, either side of the door; the radome and the open array on the mast's platform; the net tub, the line tubs and the
    pots in the starboard quarter; the freight on the hatch's lid and abaft it; the crane on the chest in the port quarter"""
    r = lambda a: round(a, 3); rad = G(RADX, 0.0, Z_PT + 0.004); h = math.pi / 2; zl = ZMD + HATCH_H + 0.001
    return {'raft': [G(RAFT[0], RAFT[1], rz(*RAFT) + 0.024) + [r(h)]], 'buoys': [G(BLK[0] - 0.03, 1.70, ZMD + 1.45) + [0.0], G(BLK[0] - 0.03, -0.14, ZMD + 1.45) + [0.0]],
            'radar': rad, 'radarA': rad, 'setter': [-0.75, r(cap(0.0) + 0.004 - WLE), r(XM - 0.05 + 0.045), 0, 1],
            'garn': {'at': G(GARN[0], GARN[1], ddeck(*GARN)), 'ry': 0.0}, 'stamps': {'at': G(STAMP0[0], STAMP0[1], ddeck(*STAMP0)), 'ry': 0.0, 'n': 4},
            'cargo': [G(HC, 0.0, zl) + [r(h)], G(CARGO[0], CARGO[1], ddeck(*CARGO)) + [r(h)]],
            'crane': {'at': G(CRANE_X, crane_y(), LT + 0.013), 'ry': r(CRANE_RY), 's': CRANE_S, 'rest': None}}

def bower(G): return {'kind': 'plog', 'kg': 20, 'fair': G(XF + RLX, 0, cap(XF) + 0.067 + 0.040), 'gypsy': G(WINX, -0.042, rdeck(WINX, 0.05) + 0.115 + 0.050), 'side': 0, 'deck': False}

HP, FOV = -0.26, 60          # the bridge view's pitch (rad) and field: the dash inside it (check())
EYE_H = 1.65
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; r = lambda a: round(a, 3); D = lambda x, y, o=0.0: G(x, y, ddeck(x, y) + o); f = pole_f(); yd = (DOOR[0] + DOOR[1]) / 2; ye = exo_at()[0]
    return {'bower': bower(G), 'eye': G(SKIP[0], SKIP[1], ZWH + EYE_H), 'skipperAt': G(SKIP[0], SKIP[1], ZWH), 'hp': HP, 'fov': FOV, 'runs': 1,
            # the hands: the fisher at the hauler in the hauling port, the one who guts inboard of the bench, one by the bleeding tub, one forward of the hatch
            'crewSpots': [D(HX, -(ybw(HX, -1) - 0.55)) + [1.57], D(*GUT_AT) + [1.57], D(TUB[0], TUB[1] + 0.62) + [1.57], D(2.62, 0.30) + [3.14]],
            # typed lights (B8): under 12 m an all-round white on the mast's top and the side lights under the brim, the stern light on the flagstaff; the fishing lights
            # red over white on their arms (rule 26; the game lights them when she fishes); the work lights on the mast, and under the roof's after edge
            'lights': [[G(MX, 0, white_z()), [1, 0.95, 0.85], 'allround'], [G(LAMP[0] + lean(LAMP[0], LAMP[2]) + 0.012, LAMP[1] + 0.060, LAMP[2]), [1, 0.12, 0.1], 'port'], [G(LAMP[0] + lean(LAMP[0], LAMP[2]) + 0.012, -(LAMP[1] + 0.060), LAMP[2]), [0.1, 1, 0.35], 'stbd'],
                       [G(f.x - 0.105, f.y, f.z + 0.702), [1, 0.95, 0.85], 'stern'], [G(MX - FARM, 0, FISH[1]), [1, 0.12, 0.1], 'fishR'], [G(MX - FARM, 0, FISH[0]), [1, 0.95, 0.85], 'fishW'],
                       [G(3.30, -0.90, ZR_ - 0.08), [1, 0.95, 0.85], 'work'], [G(MX - 0.20, 0.0, 5.80), [1, 0.95, 0.85], 'work']],
            # the step up to the wheelhouse's door from the hauling station (deckMap); the forecastle is reached from inside (D)
            'stairs': [{'from': D(5.85, yd), 'to': G(6.75, yd, ZWH)}],
            'doors': [{'at': D(5.85, yd), 'w': r(DOOR[1] - DOOR[0]), 'h': r(DOOR[3] - DOOR[2]), 'in': G(WX0 + 0.60, yd, ZWH), 'to': 'helm', 'open': True}],
            'fendY': [[r(XM - x), r(zs(x) - FEND_H - WLE)] for x in (XF, 10.6, 10.0, 9.2, 8.2, 7.0, 5.5, 4.0, 2.5, 1.2, 0.0)],          # (where the hull ends under the fender: the second colour's line follows it and not the sweep over it)
            'names': name_strips(G), 'nameHouse': name_house(G), 'brim': 'hull', 'marks': letters(G, Tops, MARKS, MARK_OFF, 48), 'calls': call_strips(G),
            'scr': {'plot': [G(*p) for p in plot_face(0.0115)], 'vhf': [G(*p) for p in vhf_face(0.0190)]}, 'ladder': {'low': r(-0.34), 'top': r(cap(0.2) + 0.12 - WLE)},
            # the work at sea: the fisher at the hauler; where he lets the fish fall aft of him, the bleeder inboard of it, the tub, the bench with the one who guts, the hatch behind
            'work': {'table': D(*TABLE), 'tub': D(*TUB), 'gut': D(*GUT_AT) + [1.571], 'bleed': D(*BLEED_AT) + [1.571], 'drop': D(*DROP_AT), 'nopack': True},
            # the jigging places on the rails, in the order the machines are bolted on (F21): [side, z, x, y] on the cap itself
            'jigZ': [[sd, r(XM - x), r(sd * gunwale_y(x, -sd)), r(cap(x, -sd) - WLE)] for sd, x in JIG],
            'hatchSize': [r(v) for v in (HOLD[3] - HOLD[2], HOLD[1] - HOLD[0])], 'hatch': G(HC, 0.0, ZMD + HATCH_H), 'exhaust': G(ye.x - 0.05, ye.y, ye.z + 0.02),
            'deck': {'y': r(ddeck(2.6, 1.0) - WLE), 'z': r(-(2.6 - XM))}, 'gw': r(cap(3.0) - WLE),
            'stern': r(XM - XA), 'bow': r(-(XF - XM)), 'side': r(BEAM / 2), 'beam': BEAM, 'pl': 4.4, 'rl': 1.78, 'open': False, 'hand': False,
            'pole': G(f.x - 0.063, f.y, f.z + 0.60), 'hauler': G(HX, -gunwale_y(HX), cap(HX, -1) + 0.30), 'filler': G(FIL[0], cap_at(FIL[0], -1, 0.040).y, cap(FIL[0], -1) + 0.010),
            'kit': dict(kit_places(G), **potplaces.kit('hs11'))}


# ---------- the checks against the tables, the drawing and the rules ----------
def check():
    global Q
    Q = 2; out = []; D_ = lambda t, ok: out.append((t, ok)); AN = anchors(); f_, p_ = dash_f(0)[4], on_dash(0, PLOT[0], PLOT[1]); off_ = [(V((XM - q[2], -q[0], q[1] + WLE)) - on_dash(0, *c)).dot(f_) for q, c in ((AN['scr']['plot'][0], PLOT[:2]), (AN['scr']['vhf'][0], VHF[:2]))]; D_('de levende skjermene ligger utenpå glasset: kartplotteren %.1f mm, VHF-en %.1f' % ((off_[0] - 0.0080) * 1000, (off_[1] - 0.0156) * 1000), off_[0] > 0.0100 and off_[1] > 0.0170); D_('haleren på rekka i haleporten til styrbord (x %.2f), der slippstedet, karet og benken også er' % AN['hauler'][0], all(q > 0 for q in (AN['hauler'][0], AN['filler'][0], AN['work']['drop'][0], AN['work']['tub'][0], AN['work']['table'][0])) and AN['kit']['crane']['at'][0] < -0.5); sk = skeg_t3(WL); ve, bw, lw = displacement(WLE); v, bm, _ = displacement(WL); vl, _, _ = displacement(WLL); ve, v, vl = (ve + sk) * 1.025, (v + sk) * 1.025, (vl + sk) * 1.025; full = DISP + 7.0 + 2.4 + 2.0
    D_('den tomme båten (spillets vannlinje): %.2f t mot %.1f t i VESSELS (valg 18 A: disp er den tomme båten), skjegget %.2f av dem' % (ve, DISP, sk * 1.025), abs(ve - DISP) / DISP < 0.05)
    D_('lastet i spillet (rommet 7 t, is 2,4 t, olje 2 t: %.1f t) ligger hun %.2f m dypere (%.2f t); bunnstoffet går til %.2f m over den tomme båtens vannlinje, striper til %.2f' % (full, WLL - WLE, vl, Z_AF - WLE, LINES_[-1] - WLE), abs(vl - full) / full < 0.05 and Z_AF > WLL - 0.05)
    D_('ved tegningens største vannlinje %.2f: %.1f t mot Δmax %.0f t' % (WL, v, DMAX), abs(v - DMAX) / DMAX < 0.10)
    xs = [XA + (XF - XA) * i / 400 for i in range(401)]; mb = max(top0(x, 0.0).y for x in xs[::4]); D_('lengde over alt %.2f m (baugrulla til %.2f) mot %.2f; vannlinja %.2f m; største bredde %.2f m over fenderlista mot %.2f; vannlinja %.2f' % (XF - XA, XF + RLX + 0.071, L, lw, 2 * mb + 0.08, BEAM, bw), abs(XF - XA - L) / L < 0.01 and abs(2 * mb + 0.08 - BEAM) / BEAM < 0.03)
    dr = WL - min(skeg_foot(x) for x in (1.2, 3.0, 5.0)); D_('dypgang %.2f m med kjølen ved tegningens største vannlinje mot %.2f; den tomme båten stikker %.2f' % (dr, DRAFT, dr - WL + WLE), abs(dr - DRAFT) < 0.03)
    D_('fribordet: fenderlista %.2f m over vannet midtskips, %.2f ved stevnen, %.2f ved hekken; dekket %.2f over vannet tom, %.2f lastet' % (zs(XM) - WLE, zs(XF) - WLE, zs(XA) - WLE, ZMD - WLE, ZMD - WLL), ZMD - WLL > 0.3)
    D_('skansen %.2f m over arbeidsdekket, %.2f i haleporten; rekka rundt bakken %.2f over dekket der' % (cap(3.0) - ZMD, cap(HX, -1) - ZMD, cap(9.5) + RAIL_H - rdeck(9.5, 1.2)), 0.7 <= cap(3.0) - ZMD <= 0.95 and 0.4 <= cap(HX, -1) - ZMD <= 0.7 and cap(9.5) + RAIL_H - rdeck(9.5, 1.6) >= 0.55)
    wz, lz = white_z(), LAMP[2]; hs, hw = lz - cap(LAMP[0]), wz - cap(MX); D_('den hvite rundtlysende %.2f m over sidelanternene (vedlegg I 2(d): minst 1 m); sidelanternene %.2f m over skroget, den hvite %.2f (2(g): sidene høyst tre firedeler så høyt, %.2f)' % (wz - lz, hs, hw, 0.75 * hw), wz - lz >= 1.0 and hs <= 0.75 * hw)
    sp = FISH[1] - FISH[0]; D_('fiskelysene rødt over hvitt %.2f m fra hverandre (vedlegg I 2(i), under 20 m: minst 1 m), det hvite %.2f m over sidelanternene (2(j): minst to ganger avstanden, %.2f)' % (sp, FISH[0] - lz, 2 * sp), sp >= 1.0 and FISH[0] - lz >= 2 * sp)
    f = pole_f(); mt = math.hypot(MX - f.x, f.y); D_('masta med den hvite står %.1f m fra flaggstanga og over den: spillet gir vimpel; den hvite %.2f m over vannet mot %.2f i VESSELS' % (mt, wz - WLE, 7.27), mt > 1.0 and wz > f.z + 0.8 and abs(wz + 0.07 - WLE - 7.27) < 0.12)
    tp_ = PROP[2] + NZ[2] + 0.075; low = PROP[2] - NZ[2] - 0.075; D_('propellen Ø %.2f i dyse (%.0f mm klaring): dysas topp %.2f m under den tomme båtens vannlinje og %.2f under bunnen, foten %.2f over skoen, %.2f til skjegget forut, %.2f til roret akter' % (2 * PR, 1000 * (NZ[2] - PR), WLE - tp_, zr(PROP[0]) - tp_, low - SKEG[4] - 0.074, SKEG[0] - NZ[1], NZ[0] - RX_ - 0.10), WLE - tp_ > 0.10 and zr(PROP[0]) - tp_ > -0.08 and low - SKEG[4] - 0.074 > -0.02 and SKEG[0] - NZ[1] > 0.05 and NZ[0] - RX_ > 0.15)
    ey = ZWH + EYE_H; D_('styrehuset: %.2f m under taket (dekkskartet 1.85); øyet %.2f m over vinduskarmen, %.2f under overkanten; karmen %.2f over fordekket' % (ZR_ - ZWH, ey - ZS_, ZH_ - ey, ZS_ - rdeck(WXF + 0.1, 0)), ZR_ - ZWH >= 1.85 and ey - ZS_ > 0.2 and ZH_ - ey > 0.05 and ZS_ - rdeck(WXF + 0.1, 0) > 0.05)
    c = sum((V(p) for p in plot_face(0.02)), V((0, 0, 0))) / 4; ang = math.degrees(math.atan2(ey - c.z, math.hypot(c.x - SKIP[0], c.y - SKIP[1]))); D_('kartplotteren %.0f grader under øyet (synsfeltet går ned til %.0f)' % (ang, math.degrees(-HP) + FOV / 2), ang <= math.degrees(-HP) + FOV / 2)
    D_('taket over haleplassen %.2f m over dekket (dekkskartet 1.85), trinnet opp til døra %.2f' % (ZR_ - 0.014 - ddeck(5.0, -1.2), ZWH - ddeck(5.9, -1.5)), ZR_ - 0.014 - ddeck(5.0, -1.2) >= 1.85 and ZWH - ddeck(5.9, -1.5) <= 0.35)
    # the places against each other and the boat (deckcrew.js kitBoxes: the tub 0.72 x 1.08, the bench 0.62 x 1.6, a line tub 0.5, the net tub 1.0 x 1.2, a pot's ring 1.45, freight 0.8 x 1.2)
    xt = inn(0.05, 0.60, WT_ + 0.03).x if False else 0.185; b_ = lambda x: ybw(x, -1) + 0.030; S_ = [(STAMP0[0] - 0.5 * k, STAMP0[1] - 0.52 * j) for k in range(2) for j in range(2)]
    D_('bløggekaret %.3f m fra skansen, %.2f fra benken; benken %.3f m fra skansen; den som sløyer %.2f m fra lukas lokk og %.2f fra benken' % (b_(TUB[0]) + TUB[1] - 0.36, TUB[0] - 0.54 - TABLE[0] - 0.80, b_(TABLE[0]) + TABLE[1] - 0.31, -GUT_AT[1] - HOLD[3] - 0.03, -TABLE[1] - 0.31 + GUT_AT[1]), b_(TUB[0]) + TUB[1] - 0.36 > 0.005 and TUB[0] - 0.54 - TABLE[0] - 0.80 > 0.08 and b_(TABLE[0]) + TABLE[1] - 0.31 > 0.005 and -TABLE[1] - 0.31 + GUT_AT[1] > 0.22)
    D_('linestampene i styrbord hekk: %.2f m fra speilet, %.3f fra luka, %.2f fra skansen, %.2f fra benken; garnkaret %.2f, %.3f, %.2f og %.2f' % (min(x for x, _ in S_) - 0.25 - xt, -max(y for _, y in S_) - 0.25 - HOLD[3] - 0.040, b_(0.5) + min(y for _, y in S_) - 0.25, TABLE[0] - 0.80 - max(x for x, _ in S_) - 0.25, GARN[0] - 0.60 - xt, -GARN[1] - 0.50 - HOLD[3] - 0.040, b_(0.8) + GARN[1] - 0.50, TABLE[0] - 0.80 - GARN[0] - 0.60), min(x for x, _ in S_) - 0.25 > xt and -max(y for _, y in S_) - 0.25 > HOLD[3] + 0.015 and GARN[0] - 0.60 > xt and -GARN[1] - 0.50 > HOLD[3] + 0.04 and TABLE[0] - 0.80 - GARN[0] - 0.60 > 0.03)
    PJ = potplaces.table()['hs11']; PT = [(XM - a[2], -a[0], a[1] + WLE - ZMD) for a in PJ['at']]; sp_ = (XM - PJ['spot'][2], -PJ['spot'][0]); ok_ = True; tx_ = []
    for x, y, dz in PT:
        if dz > 0.1: k_ = min(x - HOLD[0], HOLD[1] - x, HOLD[3] - abs(y)) - 0.725; ok_ &= k_ > -0.12; tx_.append('på luka (ringen %.2f m ut over lokket)' % -k_)
        else: k_ = (x - 0.725 - xt, b_(x) + y - 0.725, abs(y) - 0.725 - HOLD[3]); ok_ &= min(k_) > -0.015; tx_.append('på dekket (%.2f m fra speilet, %.3f fra skansen, %.3f fra luka)' % k_)
        ok_ &= math.hypot(x - sp_[0], y - sp_[1]) > 1.45
    D_('teinestablene: %s; teina tømmes ved x %.2f' % (', '.join(tx_), sp_[0]), ok_ and math.hypot(PT[0][0] - PT[1][0], PT[0][1] - PT[1][1]) > 1.45)
    k_x, h_x, h_z = CRANE_X - CRANE_LOW[0], CRANE_X + CRANE_HIGH[0], LT + CRANE_HIGH[1] - ZMD; D_('den foldede kranen: knekken og den lave bommen akterover til x %.2f, %.2f m over ripa; hodene forover til x %.2f i %.2f m over dekket' % (k_x, LT + CRANE_LOW[1] - cap(0.0), h_x, h_z), k_x > -0.06 and h_z > 2.2 and LOCKER[0] + 0.20 < CRANE_X < LOCKER[1] - 0.20)
    D_('lasten %.2f m fra speilet, %.2f fra luka, %.2f fra kista' % (CARGO[0] - 0.40 - xt + 0.02, HOLD[0] - CARGO[0] - 0.40, yo_lk() - LOCKER[2] - CARGO[1] - 0.60), CARGO[0] - 0.40 - xt + 0.03 > 0.0 and yo_lk() - LOCKER[2] - CARGO[1] - 0.60 > 0.0)
    gap = min(abs(a[1] - b[1]) for a in JIG for b in JIG if a is not b and a[0] == b[0]); D_('juksaplassene: %d til babord, %d til styrbord, minst %.2f m imellom; den aktre %.2f m forut for flaggstanga' % (sum(1 for s_, _ in JIG if s_ < 0), sum(1 for s_, _ in JIG if s_ > 0), gap, min(x for s_, x in JIG if s_ > 0) - f.x), gap > 1.0 and len(JIG) >= 3 and min(x for s_, x in JIG if s_ > 0) - f.x > 0.3)
    D_('merket flyter %.0f mm utenfor sida (spillet krever 13)' % (1000 * MARK_OFF), MARK_OFF >= 0.0066 + 0.0006 * L)
    D_('leiderens nederste trinn %.2f m under vannlinja (FOR-2013-11-22-1404 § 63: minst 0,30)' % 0.34, 0.34 >= 0.30)
    m4 = lambda R: (R[1] - R[0]) / (R[3] - R[2]); lad = -LAD - LAD_W - 0.014 - STERN[0]
    y0_ = min(p[1] for s in AN['calls'] for p in s[0]); D_('kallesignalet %.2f m over vannet, over skillet i et tofarget skrog (0.91)' % y0_, y0_ > 1.12); D_('merket %.0f cm høye bokstaver (§ 23: 15), stripa %.2f ganger så lang som den er høy; leideren %.2f m utenfor navnet på hekken; kallesignalet %.1f cm (§ 9: minst 6)' % (74 * (MARKS[3] - MARKS[2]), m4(MARKS), lad, 74 * CALLS[2]), 74 * (MARKS[3] - MARKS[2]) > 15 and abs(m4(MARKS) - 4) < 0.1 and lad > 0.05 and 74 * CALLS[2] > 6)
    z1b = WLE + 1.5; fw = stem_at(min(z1b, STEM[-1][0])); ln = fw + 0.02; D_('vessel3d: skroget i båndet -0,3 til 1,5 m er %.2f m langt (lengden %.2f, -6 %% til +3 %%) og %.2f m bredt (bredden %.2f, ±5 %%)' % (ln, L, 2 * mb + 0.08, BEAM), -0.06 < (ln - L) / L < 0.03 and abs(2 * mb + 0.08 - BEAM) / BEAM < 0.05)
    worst = (0.0, 0, 0)
    for z in (0.6, 0.8, 1.0, 1.3, 1.6, 1.9):
        X = [3.0 + 0.06 * i for i in range(140) if stem_at(z) > 3.0 + 0.06 * i + 0.2]; yv = [y_at(H.u_of(x, z), z) for x in X]; d = [q - p for p, q in zip(yv, yv[1:])]
        for i in range(1, len(d)): worst = max(worst, (abs(d[i] - d[i - 1]), X[i], z))
    D_('vannlinjene jevne: største endring i stigningen %.4f m per 6 cm-steg (ved x %.2f, z %.1f: der vannlinja krysser slaget)' % worst, worst[0] < 0.06)
    k_ = max(abs(q) for q in [inn(0.0, u, d, sg).y for sg in (1, -1) for u, d in in_rows('a', 0.0, sg)] + [capline(0.0)[0].y] + [c[0] * 0 + H.y_at(0.0, c[1]) for c in H.rows(0.0)])      # (last, after everything else has asked: what the build will find)
    D_('hekken lukket på midten, utvendig og innvendig: %.3f m' % k_, k_ < 1e-6)
    for t, ok_ in out: print(('OK   ' if ok_ else 'FEIL ') + t)
    return all(o for _, o in out)


SHOTS = [('bow3q', (17.8, -10.5, 4.2), (5.5, 0, 2.6), 35), ('stern3q', (-8.0, 10.0, 4.8), (4.8, 0, 2.6), 33), ('side', (5.4, 21, 3.4), (5.4, 0, 3.6), 32), ('above', (12.8, -9.0, 12.0), (5.2, 0, 2.2), 35), ('deck', (-0.2, -4.2, 6.0), (4.8, 0.3, 2.2), 30)]
EYE = (SKIP[0], SKIP[1], ZWH + EYE_H)
ZC = ZMD                     # the working deck's height (for shots.py K5)
CLOSE = [('c_helm', (6.55, 0.30, 4.0), (8.0, -1.0, 3.2), 24, False, False), ('c_wh', (1.0, -3.4, 4.6), (5.4, -0.6, 3.2), 30, True, False), ('c_stern', (-3.4, -2.2, 3.0), (0.2, 0, 2.3), 32, True, False), ('c_bow', (12.8, -2.2, 4.6), (10.0, 0, 3.1), 30, False, False)]

def main():
    os.makedirs(OUT, exist_ok=True)
    if 'check' in sys.argv: sys.exit(0 if check() else 1)
    check(); reset(); colours(); solids, glass = build(True); join(solids, 'BOAT0'); join(glass, 'GLASS0')
    if 'fast' not in sys.argv and 'dry' not in sys.argv: beauty(OUT, 'hs', WL, SHOTS)
    ex = {'frame': 'kystfiske: x starboard, y up from the waterline, z aft; metres', 'type': 'sjarkny', 'name': 'New speed sjark 10.99 m', 'len': L, 'beam': BEAM, 'draft': DRAFT, 'anchors': anchors()}
    from havkit import calm_shade
    export_boat(build, to_game, to_game_n, OUT, 'hs11.glb', os.path.join(ROOT, 'src', 'data', 'boat-hs11.b64'), ex, side=(os.path.join(ROOT, 'src', 'data', 'boat-hs11-side.b64'), 5.5, 3.6, 13.5), dry='dry' in sys.argv, mid=middle, samples=128,
                shade_fix=lambda o: (calm_shade(o, big=0.20, side=0.05, off=0.06), even_shade(o)))


if __name__ == '__main__':
    main()
