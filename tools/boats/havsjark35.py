"""Havsjarken: a 35 ft Norwegian GRP sjark of the seventies and eighties the way the working boats of the type look: a painted hull up to a
black rubber fender at the joint with the deck moulding, and over it the white topsides that lean in all round the boat with a moulded
ledge along their foot; a raised foredeck with the wheelhouse on its after end, the working deck aft with the hold's hatch, the gear tower to
port that carries the mizzen, and the cargo boom from the mast on the roof (steg 303, 29.12.2026; the third model).

Built after photographs of five boats of the type (docs/skipsmodeller/havsjark-grunnlag.md kap. 10 has the sources and the list of what the
second model lacked; no photograph is in the repository). The profile is measured on one of them, taken square from the side: the fender's
line, the topsides' height and lean, the stem's rake, the wheelhouse, the masts. The game's boat (VESSELS.sjark): 10.57 x 4.10 m, 1.60 m
draft with the keel, 12 t, 180 hp. The working deck's height, the hatch, the setting port in the stern (Jonas: «Åpning i hekken») and every
place the game works at are the second model's; the wheelhouse's door stands aft now, as on every photograph.

The hull is ONE surface: both sides round the stern with the keel, the topsides, the bulwark's cap and inside, the working deck, the steps
and the foredeck share their points (Mesh). Openings are real holes: the freeing slots, the portholes, the setting port, the outlets. The
parts come from hullkit.py, fittings.py, skitt.py and sjarkkit.py.

Paint: 1 the hull under the fender, 2 the wheelhouse's brim and the topsides' ledge, 3 the white: the topsides, the house, the tower,
4 the decks. The registration mark stands white on a black plate of its own, so it reads whatever she is painted.

Nothing that can be bought is modelled in (the game sets the deck kit at the places in kit, 19.10.2026): no hauler, no tubs, no liferaft,
no radar, no ring buoys, no setter. The plotter and the VHF are standard on this boat (VESSELS.sjark.std) and are part of her. The riding
sail is two parts of its own ('sail' set, 'sailf' furled): set at sea, furled in port.

    pip install bpy==4.5.4   (Python 3.11)
    python3.11 tools/boats/havsjark35.py            -> src/data/boat-havsjark35.b64 (+ the side picture), renders in tools/boats/out/
    python3.11 tools/boats/havsjark35.py fast       -> the same without the renders
    python3.11 tools/boats/havsjark35.py fast dry   -> no renders, the GLB only in tools/boats/out
    python3.11 tools/boats/havsjark35.py check      -> the checks against the tables, the data and the rules only

Frame: x forward from the stern's foremost point at the fender, y to port, z up from the keel's underside (the base line); the loaded
waterline is z = 1.60 and the empty boat's, the game's sea, z = 1.57. The tables are given over the game's sea (w() lifts them)."""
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
L = 10.57; BEAM = 4.10; DRAFT = 1.60; DISP = 12.0             # VESSELS.sjark
WL = 1.60; WLE = WL - 0.03   # the loaded waterline; the empty boat's: the game's water plane (y = 0)
XA = 0.0; XF = 10.57; XM = (XA + XF) / 2; HB = BEAM / 2
X_KA = 1.80                  # the keel's after edge, the forward side of the propeller's aperture
SLB = 0.012                  # the paint lines rise 12 mm a metre forward of midships
Z_AF = WL + 0.05; Z_BT = WL + 0.11                            # the red antifouling to 5 cm over the water, a thin black line over it
def w(t): return [(x, z + WLE) for x, z in t]


# ---------- the lines (metres; heights over the game's sea): the hull up to the fender's line, measured on the photograph square from the side;
# the breadths and the bottom after the boats on the slip and the published beam and draft (check(): 12 t) ----------
RUB = w([(XA, 1.12), (1.0, 1.075), (2.0, 1.045), (3.3, 1.03), (5.0, 1.045), (6.0, 1.07), (7.5, 1.135), (8.65, 1.23), (9.6, 1.335), (XF, 1.46)])
BS = [(XA, 1.76), (1.0, 1.85), (2.5, 1.945), (4.0, 1.995), (5.3, 2.010), (6.5, 1.975), (7.5, 1.855), (8.3, 1.640), (9.0, 1.335), (9.6, 0.985), (10.0, 0.700), (10.3, 0.440), (10.47, 0.245), (10.54, 0.130), (XF, 0.0)]
BW = [(XA, 1.40), (1.0, 1.575), (2.5, 1.735), (4.0, 1.795), (5.3, 1.775), (6.5, 1.615), (7.4, 1.325), (8.2, 0.935), (8.9, 0.535), (9.4, 0.24), (9.67, 0.055), (XF, -0.60)]
KEEL = [(X_KA, 0.03), (2.1, 0.0), (4.6, 0.0), (6.0, 0.05), (7.0, 0.165), (7.8, 0.355), (8.4, 0.60), (8.9, 0.885), (9.3, 1.18), (9.65, 1.56),
        (9.95, 2.035), (10.25, 2.515), (XF, 3.029)]
ZROOT = [(XA, 1.45), (0.6, 1.325), (1.2, 1.18), (2.0, 1.02), (3.0, 0.905), (4.2, 0.835), (5.4, 0.825), (6.4, 0.86), (7.4, 0.94), (8.2, 1.04)]
WKB = [(X_KA, 0.0), (X_KA + 0.18, 0.095), (3.6, 0.105), (6.8, 0.095), (8.6, 0.066), (XF, 0.048)]   # the keel's (the stem's) half siding
XR = 0.52                    # the stern's corners: the superellipse from here aft (a gently bowed transom with round corners)
H = Lines(RUB, BS, BW, KEEL, ZROOT, WKB, WL, XR, 4.2, 0.17, (0.30, 0.44, 0.30), flare=(6.6, 9.4, 0.22))
_y0 = H.y_at
def y_at(x, z):
    """the outside's half-breadth, the stem rounded in plan: the last centimetres to the stem's fore edge drawn round, as a moulding is"""
    y = _y0(x, z)
    if x < 8.2: return y
    d = H.stem_x(z) - x
    if d <= 0: return 0.0 if x > 9.0 else y
    k = wk(x) * 0.85; r = 0.060; r2 = y * y - (k * max(0.0, 1 - d / 0.09)) ** 2 + 2 * r * d * max(0.0, 1 - d / 0.32) ** 2
    return lerp(y, math.sqrt(max(0.0, r2)), ss(8.3, 9.2, x))
H.y_at = y_at
zs, hbs, hbw, kb, wk, zr, x_of, stem_x, nrm, skin, stern_x = H.zs, H.hbs, H.hbw, H.kb, H.wk, H.zr, H.x_of, H.stem_x, H.nrm, H.skin, H.stern_x


# ---------- the topsides: the white moulding over the fender ----------
AFTC = w([(XA, 1.56), (1.5, 1.515), (3.3, 1.495), (5.6, 1.50)])                                    # the bulwark's cap round the working deck
FOREC = w([(5.1, 1.772), (6.0, 1.79), (7.5, 1.825), (8.65, 1.885), (9.6, 1.925), (XF, 1.95)])      # and of the raised foredeck
X_BR = (5.20, 5.54)          # the break: the cap's slope from the one up to the other
WAIST = (3.72, 3.86, 5.16); GW = 1.28 + WLE                   # the starboard waist, cut down where the line and the nets are hauled: from, full depth, to; its cap
def cap(x, sg=1):
    """the cap's height at x on the side sg"""
    a = interp(AFTC, x); f = interp(FOREC, x); x0 = X_BR[0]
    if sg < 0:
        if WAIST[0] < x <= WAIST[2]: a = lerp(interp(AFTC, WAIST[0]), GW, min(1.0, (x - WAIST[0]) / (WAIST[1] - WAIST[0])))
        elif x > WAIST[2]: a = GW; x0 = WAIST[2]
    return a if x <= x0 else f if x >= X_BR[1] else lerp(a, interp(FOREC, X_BR[1]), (x - x0) / (X_BR[1] - x0))
LEDGE = (0.150, 0.172)       # the moulded ledge along the topsides' foot: under it, over it (above the fender's line)
def inset(h):
    """how far the topsides lean in at h over the fender's line: a finger's breadth up to the ledge, the ledge itself, ten degrees over it"""
    if h <= LEDGE[0]: return 0.016 * max(0.0, h) / LEDGE[0]
    if h <= LEDGE[1]: return 0.016 + 0.032 * (h - LEDGE[0]) / (LEDGE[1] - LEDGE[0])
    return 0.048 + 0.175 * (h - LEDGE[1])
def top0(x, h, sg=1):
    """the topsides' outside at the station x, h over the fender's line: the fender's own plan drawn in, more at the stem and the stern"""
    d = inset(h); z = zs(x) + h; wf = max(0.0, (x - 6.3) / (XF - 6.3)) ** 1.7; wa = 1 - ss(0.45, 3.4, x)
    return V((x + 1.25 * d * wa - 2.3 * d * wf, sg * y_at(x, zs(x)) * (1 - 0.5 * d), z))
def topn(x, h, sg=1):
    """the way out of the topsides there"""
    x = min(max(x, 0.0), XF); e = 0.012; a, b = max(0.0, x - e), min(XF, x + e); u = top0(b, h, 1) - top0(a, h, 1); k = 0.02; v = top0(x, h + k, 1) - top0(x, h - k if h > k else 0.0, 1); n = u.cross(v)
    if x < 1e-4: n = V((-1, 0, 0.2))
    elif x > XF - 1e-4: n = V((1, 0, 0.45))
    n = n if n.length > 1e-12 else V((0, 1, 0)); n = n.normalized(); c = V((n.x, n.y, n.z)); c = c if c.y > 0 or x > XF - 0.02 or x < 1e-4 else -c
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
    return topside(x, z, sg, o) if z > zs(min(max(x, 0.0), XF)) + 0.002 else skin(x, z, sg, o)


# ---------- the mouldings of the hull's outside ----------
FEND_H = 0.036               # the black rubber fender over the joint: half its height; 3.8 cm out
KN = w([(XA, 0.74), (1.1, 0.675), (3.0, 0.615), (5.0, 0.595), (7.1, 0.625), (9.0, 0.735), (XF, 0.83)])     # the moulded knuckle, a hand's breadth over the water amidships, right round her
KN_O = 0.020                 # how far the side over it stands out of the side under it
def z_kn(x): return interp(KN, x)
def z_deck(x): return WLE + 0.56 + 0.01 * x
def off(x, z):
    """how far the moulded outside stands out of the lines: the side over the knuckle laps out over the one under it and runs back into the lines
    up to the fender"""
    zk = z_kn(x); o = KN_O * max(0.0, 1 - (z - zk) / max(0.05, zs(x) - 0.05 - zk)) if z > zk else 0.0
    return o * (ss(0.05, 0.20, stem_x(z) - x) if x > 9.0 else 1.0)
H.off = off
NB, NT = 11, 4               # rows over the bottom and over the side from the knuckle to the fender (near)
KH = (0.0035, 0.020, 0.055, 0.110)                                         # the nose's rows over the stem's fore edge
def section(x, fine=None):
    """the hull's outside at x from the keel's underside at the centre line up to the fender's line: [(y, z, kind of the strip over it, how
    far out)], the same count at every station. k the keel and the stem's nose, b the body"""
    hi = Q == 2 if fine is None else fine; s = zs(x); z0 = zr(x); w0 = H.body(x)[0][0]; e = ss(8.35, 9.0, x); out = []
    if x >= X_KA - 1e-9: zk = kb(x); wd = min(wk(x), w0) if w0 > 0 else wk(x)
    else: zk = z0; wd = 0.0
    nk = 3 if hi else 1; out.append((0.0, zk, 'k', 0.0)); KZ = KH if hi else (0.02, 0.11); top = max(1e-4, s - zk - 0.03 if s - zk > 0.04 else (s - zk) * 0.16)
    kz = lambda k: zk + min(KZ[k], top * 0.999)
    for k in range(nk): t = k / nk; z = lerp(lerp(zk, z0, t), kz(k), e); out.append((lerp(lerp(wd, w0, t), y_at(x, z), e), z, 'k', 0.0))
    zl = lerp(z0, kz(nk), e); zn = max(min(z_kn(x), s - 0.03), z0 + 0.02 if e < 1 else zl); nb, nt = (NB, NT) if hi else (6, 2) if Q else (3, 1)
    A = H.arc_pts(x, zn, nb)
    for k in range(nb): z = lerp(A[k][1], lerp(zl, max(zl, zn), k / nb), e); out.append((max(A[k][0], w0 if k == 0 else 0.0) if e <= 0 else y_at(x, z), z, 'b', 0.0))
    P = [zn] + ([zn + 0.005] if hi else []) + [lerp(zn, s, k / nt) for k in range(1, nt + 1)]
    for i, z in enumerate(P):                 # (forward, the rows under the stem's nose run together on its edge)
        o = 0.0 if i == 0 else off(x, z); out.append((y_at(x, z), z, 'b', o) if (z > zl and not (i == 1 and hi and zn <= zl + 1e-6)) or e <= 0 else (y_at(x, zl), zl, 'b', 0.0))
    return out
EDGE = [(0.030, 0.0), (0.014, -0.003), (0.004, -0.012), (0.0, -0.026)]      # the cap's rolled outer edge (under the cap, out)
def rows_top(x, sg):
    """the topsides' rows at x: how high over the fender's line, the cap's rolled edge last ((h, out) each)"""
    hc = cap(x, sg) - zs(x)
    if Q < 2: return [(LEDGE[0], 0.0), (LEDGE[1], 0.0), (hc, 0.0)] if Q else [(hc, 0.0)]
    lo = [(0.036, 0.0), (0.095, 0.0), (LEDGE[0] - 0.004, 0.0), (LEDGE[0] + 0.004, 0.0015), (LEDGE[1] - 0.003, 0.0015), (LEDGE[1] + 0.007, 0.0)]; a, b = LEDGE[1] + 0.007, hc - EDGE[0][0]; n = 4
    return lo + [(lerp(a, b, k / n), 0.0) for k in range(1, n)] + [(hc - u, o) for u, o in EDGE]


# ---------- colours: an ochre hull under cream white topsides, the brim and the ledge in the hull's darker tone, worn grey-green decks, red
# antifouling (zones: 1 the hull, 2 the brim and the ledge, 3 the topsides, the house and the tower, 4 the decks; 10j-paint.js) ----------
C = {}
def colours():
    w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, rgb, g, zone=z, metal=metal, emit=emit))
    w('af', (0.36, 0.055, 0.045), 0.10); w('boot', (0.045, 0.045, 0.050), 0.30); w('hull', (0.74, 0.40, 0.055), 0.45, 1); w('band', (0.50, 0.245, 0.035), 0.42, 2); w('slot', (0.085, 0.060, 0.030), 0.10)
    w('white', (0.865, 0.850, 0.785), 0.40, 3); w('inner', (0.80, 0.78, 0.71), 0.25); w('deck', (0.60, 0.585, 0.500), 0.08, 4)
    w('steel', (0.70, 0.72, 0.74), 0.80, 0, 0.8); w('chrome', (0.84, 0.85, 0.87), 0.95, 0, 0.9); w('galv', (0.50, 0.52, 0.53), 0.40, 0, 0.5); w('alu', (0.60, 0.62, 0.64), 0.50, 0, 0.6); w('check', (0.58, 0.60, 0.62), 0.45, 0, 0.6)
    w('dark', (0.11, 0.12, 0.13), 0.25); w('black', (0.035, 0.035, 0.040), 0.4); w('rubber', (0.045, 0.046, 0.052), 0.20); w('frame', (0.07, 0.07, 0.08), 0.45); w('plate', (0.030, 0.031, 0.035), 0.30)
    w('screen', (0.03, 0.05, 0.07), 0.9); w('bezel', (0.15, 0.17, 0.21), 0.4); w('cush', (0.055, 0.055, 0.060), 0.45); w('switch', (0.20, 0.21, 0.22), 0.4); w('dial', (0.10, 0.105, 0.11), 0.3); w('mark', (0.90, 0.90, 0.86), 0.3); w('needle', (0.90, 0.35, 0.10), 0.4)
    w('wood', (0.42, 0.21, 0.095), 0.55); w('wheel', (0.36, 0.17, 0.075), 0.65); w('brass', (0.72, 0.58, 0.28), 0.8, 0, 0.9); w('sole', (0.24, 0.24, 0.25), 0.15); w('quilt', (0.47, 0.35, 0.22), 0.30); w('grain', (0.45, 0.28, 0.15), 0.45); w('plank', (0.50, 0.39, 0.27), 0.10)
    w('canvas', (0.055, 0.155, 0.38), 0.08); w('rope', (0.62, 0.60, 0.53), 0.1); w('green', (0.065, 0.42, 0.33), 0.12); w('orange', (0.80, 0.30, 0.08), 0.12); w('hose', (0.62, 0.50, 0.16), 0.35); w('lag', (0.46, 0.47, 0.47), 0.15)
    w('prop', (0.62, 0.45, 0.22), 0.7, 0, 0.9); w('anode', (0.55, 0.56, 0.55), 0.2); w('iron', (0.215, 0.150, 0.115), 0.15); w('cabin', (0.05, 0.05, 0.06), 0.2); w('yellow', (0.74, 0.62, 0.06), 0.35); w('mast', (0.84, 0.84, 0.80), 0.45); w('curtain', (0.34, 0.30, 0.27), 0.05)
    w('sail', (0.055, 0.155, 0.38), 0.08); w('sailedge', (0.038, 0.105, 0.27), 0.08); w('sailseam', (0.045, 0.125, 0.31), 0.08)
    w('lampR', (0.90, 0.10, 0.08), 0.8, 0, 0, 0.5); w('lampG', (0.10, 0.80, 0.25), 0.8, 0, 0, 0.5); w('lampW', (1.0, 0.97, 0.88), 0.8, 0, 0, 0.5); w('lens', (0.95, 0.94, 0.85), 0.9); w('red', (0.70, 0.05, 0.04), 0.6); w('board', (0.88, 0.88, 0.85), 0.35)
    C['glass'] = mat('glass', (0.07, 0.10, 0.13), 0.95)

def paint_line(x, z0):
    """a paint line's height at x: z0 amidships, rising SLB a metre forward (the plane build() cuts it with)"""
    return z0 + SLB * (x - XM)


# ---------- where the lettering is, and the openings ----------
# (strips four times as long as they are high, the letters three quarters of it: view3d/13-instruments.js markTex; u is 1 less the height over the fender)
MARKS = (7.02, 8.02, 0.530, 0.780)     # the registration mark's black plate on each bow, on the white between the ledge and the deck's edge (18 cm letters, § 23)
STERN = (0.60, 0.640, 0.420)           # the name and the home port across the stern on the hull, between the knuckle and the fender: half their width; top and foot under the fender's line
def lettered(x, h):
    """1 where lettering is on her side (x along, h over the fender), fading out round it: clean there, the dirt kept off"""
    a, b, c, d = MARKS; u = 1 - h; return ss(0.16, 0.03, max(a - x, x - b, 0.0)) * ss(0.05, 0.005, max(c - u, u - d, 0.0))
SLOTS = (1.20, 2.95, 4.55); SLOT = (0.36, 0.044, (0.225, 0.325))       # the freeing slots, in pairs one over the other: where; long, high, how far under the fender's line (no flaps, Jonas)
SLOT_A = 1.17                          # and a pair on each quarter in the stern: how far out from the middle
PORTS = [(5.84, 0.390), (6.66, 0.375)]; PORT_R = 0.105                 # the portholes in the topsides (the engine's room, the galley): x, over the fender
BILGE = (4.30, -1, 0.38); OUTS = [(4.30, -1, 0.38, 0.018), (5.05, -1, 0.33, 0.030), (5.35, 1, 0.42, 0.018), (6.30, -1, 0.44, 0.016), (3.60, 1, 0.38, 0.022)]     # the bilge pump, the engine's cooling water, the sink, the toilet, the deck wash's overflow: x, side, height, radius
SPORT = (-0.74, -0.18, 1.235)          # the setting port in the stern (Jonas: «Åpning i hekken»): y from, to; the sill's height over the sea


# ---------- the wear, a corner at a time: gelcoat of 1985, worked every day (what runs and stains is dirt()) ----------
def wear(p, m, n):
    x, y, z = p; nm = m.name; side = 1 if y > 0 else -1; xs_ = min(max(x, 0.0), XF)
    if nm == 'hull':
        up = zs(xs_) - z; v = 0.985 + 0.05 * n3(x * 2.6, z * 5.0, side) + 0.025 * n3(x * 9.0, z * 2.0, side * 4.0); kn = 0.15 * ss(0.030, 0.002, abs(z - z_kn(xs_) + 0.006)) * (1.0 if z < z_kn(xs_) + 0.002 else 0.2)
        grime = 0.18 * ss(0.20, 0.0, z - paint_line(x, Z_BT)) * (0.55 + 0.45 * ss(-0.3, 0.3, n3(x * 5.0, side * 2.0, 1.0))); scuff = 0.14 * ss(0.10, 0.6, n3(x * 6.0, z * 2.0, side * 3.3)) * ss(0.30, 0.0, abs(up - 0.35)) * ss(9.4, 7.5, x); fend = 0.10 * ss(0.09, 0.0, up)
        fade = 0.34 * ss(-0.05, 0.6, n3(x * 0.9, z * 1.6, side * 7.1)) * (0.4 + 0.6 * ss(0.5, 0.1, up)); f = v * (1 - grime) * (1 - scuff) * (1 - kn) * (1 - fend); c = toward(m, (0.76, 0.50, 0.17), fade)                   # the ochre chalks paler where the sun stands on it
        return [c[0] * f, c[1] * f, c[2] * f, (1 - 0.5 * grime) * (1 - 0.5 * scuff) * (1 - 0.7 * kn) * (1 - 0.35 * fade)]
    if nm == 'band':
        v = 0.95 + 0.20 * ss(0.0, 0.6, n3(x * 3.0, z * 7.0, y * 3.0)); g = 0.10 * ss(0.2, 0.7, n3(x * 8.0, z * 14.0, side * 2.0)); c = toward(m, (0.62, 0.38, 0.14), 0.28 * ss(0.0, 0.7, n3(x * 1.4, y * 1.4, z * 2.0))); return [q * v * (1 - g) for q in c] + [min(1.0, 0.9 + 0.1 * v) * (1 - 0.5 * g)]
    if nm in ('af', 'boot'):
        v = 0.90 + 0.30 * n3(x * 2.5, z * 6.0, y * 2.0); g = ss(WL - 0.14, WL + 0.02, z) * (0.35 + 0.65 * ss(-0.3, 0.4, n3(x * 3.0, side * 1.3, 4.1))) * (0.45 if nm == 'af' else 1.0); return [v * (1 - 0.25 * g), v * (1 + 0.8 * g), v * (1 + 0.15 * g)]
    if nm == 'white':
        s = zs(xs_); h = z - s; v = 0.98 + 0.05 * n3(x * 4.0, y * 4.0, z * 4.0); lo = 0.0; inn_ = x < X_S2 and abs(y) < y_at(xs_, s) - 0.16 and h < 0.50 and not in_plan(x, y)
        if inn_: lo = 0.17 * ss(0.30, 0.0, z - z_deck(xs_)) + 0.13 * ss(0.05, 0.55, n3(x * 7.0, y * 2.0, z * 5.0)) + 0.05                                     # the bulwark's inside worked against: slime, scuffs
        elif n.z > 0.6 and x < X_BR[0] and h < 0.52: lo = 0.10 * ss(0.05, 0.5, n3(x * 7.0, y * 7.0, 2.0)) + 0.14 * ss(1.2, 0.2, abs(x - 4.3)) * (1.0 if side < 0 else 0.4)       # the cap: the line and the boxes go over it
        elif h > 0.7 and x > 5.5 and abs(n.z) < 0.6: lo = 0.10 * ss(0.16, 0.0, z - cap(xs_)) + 0.05 * ss(0.1, 0.5, n3(x * 11.0, y * 3.0, z * 1.5))              # splashes round the house's foot
        elif h < 0.2: lo = 0.10 * ss(0.05, 0.0, abs(h - LEDGE[0] + 0.004)) + 0.05 * ss(0.05, 0.0, h)                                                     # under the ledge
        yl = 0.30 * ss(0.05, 0.7, n3(x * 1.5, y * 1.5, z * 2.0 + 5)) * (1 - (0.8 * lettered(x, h) if h < 0.6 else 0.0)); c = toward(m, (0.80, 0.755, 0.62), yl); return [q * v * (1 - lo) for q in c] + [1 - 0.7 * lo]
    if nm == 'deck':
        w_ = 0.0
        for a, b, r in ((4.5, -0.95, 0.70), (4.9, 0.15, 0.75), (2.0, -0.85, 0.65), (3.2, -1.0, 0.60), (0.8, -0.3, 0.65), (4.4, 1.1, 0.5), (8.9, 0.3, 0.6), (6.6, -1.5, 0.35), (6.6, 1.5, 0.35)): w_ = max(w_, ss(r, 0.05, math.hypot(x - a, y - b)))      # walked and worked pale
        v = 0.96 + 0.10 * n3(x * 5.0, y * 5.0, 1.0) - 0.12 * ss(0.10, 0.6, n3(x * 9.0, y * 9.0, 6.0)); br = 0.50 * ss(0.0, 0.55, n3(x * 2.3, y * 2.3, 8.0)) * (1.0 if x < 5.7 else 0.35); c = toward(m, (0.42, 0.30, 0.17), br * (1 - 0.5 * w_)); c = [q * (1 + 0.14 * w_) for q in c]      # brown from rust and fish where nobody scrubs
        return [q * v for q in c] + [min(1.0, v)]
    if nm in ('inner', 'quilt'): d = 0.12 * ss(0.05, 0.55, n3(x * 9.0, y * 3.0, z * 2.4)); v = (0.98 + 0.05 * n3(x * 4.0, y * 4.0, z * 4.0)) * (1 - d); return [v, v, v * (1 - 0.10 * d)]
    if nm in ('wood', 'wheel', 'grain', 'plank'): g = 0.95 + 0.14 * n3(x * 3.0, y * 16.0, z * 16.0) + 0.06 * n3(x * 9.0, y * 40.0, z * 40.0); return [g, g, g]
    if nm in ('galv', 'lag'): v = 0.92 + 0.22 * n3(x * 11.0, y * 11.0, z * 11.0); return [v, v, v]
    if nm in ('alu', 'steel', 'check'): v = 0.95 + 0.16 * n3(x * 9.0, y * 9.0, z * 9.0); return [v, v, v * 1.01]
    if nm == 'mast': r = ss(0.30, 0.65, n3(x * 9.0, y * 9.0, z * 5.0)); v = 0.97 + 0.06 * n3(x * 5.0, y * 5.0, z * 3.0); return [q * v for q in toward(m, (0.56, 0.38, 0.22), 0.55 * r)]
    if nm == 'iron': v = 0.9 + 0.6 * ss(0.0, 0.5, n3(x * 7.0, y * 7.0, z * 7.0)); return [v * 1.22, v, v * 0.86]
    if nm == 'board': st = ss(-0.05, 0.45, n3(x * 9.0, y * 9.0, 4.0)) * (0.55 if n.z > 0.5 else 0.25); v = 0.95 + 0.06 * n3(x * 20, y * 20, z * 20); return [q * v for q in toward(m, (0.60, 0.36, 0.30), 0.55 * st)]
    return None


# ---------- the inside: the cap, the bulwark's wall, the working deck, the steps up beside the house, the raised foredeck flush with the topsides ----------
WX0, WX1 = 5.60, 7.88; WY = 1.22; WM = 6.60                    # the wheelhouse: its after wall, its front, half its width, its middle
WZF = WLE + 0.50                                               # its walls' foot, under the working deck
PLAN = [(WX0, -WY), (7.22, -WY), (7.68, -0.82), (WX1, -0.35), (WX1, 0.35), (7.68, 0.82), (7.22, WY), (WX0, WY)]       # counter-clockwise seen from above, from aft to starboard
def in_plan(x, y): return WX0 - 0.01 < x < 7.9 and abs(y) < WY + 0.03
X_S1, X_S2 = 5.90, 6.18; Z_S = (WLE + 0.985, WLE + 1.375)      # the moulded steps beside the house: where the second one and the side deck start; the steps' heights
INR = [(0.0, 0.052), (0.003, 0.070), (0.010, 0.080), (0.022, 0.080), (0.040, 0.070)]                    # the cap's inner half: under the cap, in from its outer edge
WT_ = 0.066                                                    # the bulwark's thickness under the cap
def z_floor(x): return z_deck(x) if x <= WX0 + 0.02 else Z_S[0] if x <= X_S1 else Z_S[1] if x <= X_S2 else cap(x)
_PL = {}
def capline(x, sg):
    """the cap's outer edge at the station x (port side), the way out in plan there"""
    k = (round(x, 5), sg)
    if k not in _PL:
        h = lambda u: cap(u, sg) - zs(u); p = top0(x, h(x), 1); n = topn(x, h(x), 1); n = V((n.x, n.y, 0)); n = n.normalized() if n.length > 1e-6 else V((1, 0, 0)); _PL[k] = (p, n)
    return _PL[k]
def inn(x, u, d, sg=1):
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
def fore(x, d):
    """a point on the foredeck's edge at station x, d in from it: the edge is moulded round into the deck"""
    xl = x_lim(d); q = inn(min(x, xl), 0.0, d)
    if x > xl: q.y = 0.0
    return q
FE = [(0.0, 0.050), (-0.004, 0.090)]                           # the foredeck's rounded edge: under the cap, in from it
def house_y(x):
    """the wheelhouse's foot in plan: its half width at x"""
    c = corners()                                                 # (round the after corners, e_styrhus)
    if x < c[0][0]: a, b = next(((a, b) for a, b in zip(c[1:], c) if a[0] - 1e-9 <= x <= b[0]), (c[-1], c[-2])); return lerp(a[1], b[1], (x - a[0]) / (b[0] - a[0])) - 0.012
    if x < 7.22: return WY - 0.01
    if x < 7.68: return lerp(WY - 0.01, 0.81, (x - 7.22) / 0.46)
    return lerp(0.81, 0.34, (x - 7.68) / 0.20) if x < WX1 - 0.012 else 0.0
def fcamb(y, yo): return 0.055 * ss(0.0, 0.55, yo) * (1 - min(1.0, abs(y) / max(1e-3, yo)) ** 2)
def rdeck(x, y):
    """the foredeck's height at x, y: flush with the topsides' edge, 5 cm of camber"""
    return cap(min(x, XF)) + 0.004 + fcamb(y, max(1e-3, fore(x, FE[1][1]).y))
def dcamb(x, y): return 0.022 * (1 - min(1.0, abs(y) / 1.75) ** 2)
def ddeck(x, y=0.0): return z_deck(x) + dcamb(x, y)
def ybw(x, sg=1): return inn(x, cap(x, sg) - z_deck(x), WT_ + 0.03, sg).y       # the bulwark's foot on the working deck
def in_rows(part, x, sg):
    """the bulwark's inside from the cap down to the floor there: (under the cap, in from its edge)"""
    if part == 'r': return FE if Q == 2 else FE[1:]
    f = cap(x, sg) - z_floor(x) if part != 'a' else cap(x, sg) - z_deck(x)
    if Q < 2: return [(0.0, 0.078), (f, 0.085)] if Q else [(f, 0.08)]
    return INR + [(lerp(0.040, f, t), lerp(0.070, WT_, min(1.0, 3 * t))) for t in (0.18, 0.40, 0.62, 0.80)] + [(f - 0.034, WT_ + 0.004), (f - 0.012, WT_ + 0.014), (f - 0.003, WT_ + 0.028), (f, WT_ + 0.046)]

def stations():
    X = H.round_stations({2:26, 1:11, 0:8}[Q]); step = {2:0.205, 1:0.30, 0:0.70}[Q]; m = max(1, round((9.3 - XR) / step)); X += [XR + (9.3 - XR) * k / m for k in range(1, m + 1)]
    X += {2:[9.3 + 0.075 * k for k in range(1, 15)], 1:[9.5, 9.8, 10.05, 10.25, 10.38], 0:[9.8, 10.25]}[Q]; X += [XF - d for d in {2:(0.115, 0.090, 0.070, 0.052, 0.036, 0.022, 0.011, 0.004, 0.001), 1:(0.10, 0.05, 0.015), 0:(0.05,)}[Q]]
    br = [X_BR[0], X_BR[1], WAIST[0], WAIST[1], WAIST[2]]; sp = [XA, WX0 + 0.02, X_S1, X_S2, 7.22, 7.68, WX1 - 0.012, XF] + br + ([WX0 + 0.036, WX0 + RC] if Q == 2 else [WX0 + RC]) if Q else [XA, WX0 + 0.02, X_S2, 7.68, XF] + br
    if Q == 2:
        sp += [X_KA - 0.0006, X_KA, X_KA + 0.05, X_KA + 0.11, X_KA + 0.18]; sp += [x_lim(d) for _, d in FE]
        sp += stem_stations(lambda x: kb(x) + KH[3] if x >= X_KA else 0.0, [z_kn, lambda x: z_kn(x) + 0.005] + [lambda x, t=t: lerp(z_kn(x), zs(x), t) for t in (0.2, 0.4, 0.6, 0.8)], 8.2, XF - 0.004)
    else: sp += [X_KA - 0.0006, X_KA, X_KA + 0.18] + stem_stations(lambda x: kb(x) + KH[3] if x >= X_KA else 0.0, [z_kn] if Q else [], 8.2, XF - 0.004)
    g = {2:0.020, 1:0.07, 0:0.13}[Q]; X = [x for x in X if all(abs(x - s) > (g if 0.05 < x < 10.3 else 0.0006) for s in sp)] + sp
    return sorted(set(round(x, 5) for x in X if XA <= x <= XF))

def hull_shell(M):
    """both sides round the stern in one: the keel and the stem's round nose, the hull with its knuckle, over the fender's line the white topsides
    leaning in with their ledge, the cap, the wall inside, the working deck, the steps and the foredeck"""
    xs = stations(); hi = Q == 2; S = {1:{}, -1:{}}; NH = None
    for sg in (1, -1):
        for x in xs:
            R = []
            for y, z, k, o in section(x): n = nrm(min(x, XF - 0.0015), z); R.append((x_of(x, z) + n[0] * o, max(0.0, y + n[1] * o) if y > 0 and x > XA + 1e-9 else 0.0, z, k))
            NH = len(R) - 1; R[-1] = R[-1][:3] + ('w',)
            for i, (h, o) in enumerate(rows_top(x, sg)): p = top0(x, h, 1); n = topn(x, h, 1); st = hi and i in (2, 3, 4) or Q == 1 and i == 0; R.append((p.x + n.x * o, max(0.0, p.y + n.y * o) if 1e-9 < x < XF - 1e-6 else 0.0, p.z, 's' if st else 'w'))
            S[sg][x] = R
    for sg in (1, -1):
        for a, b in zip(xs, xs[1:]):
            Sa, Sb = S[sg][a], S[sg][b]; n = nrm((a + b) / 2, 2.2)
            for j in range(len(Sa) - 1):
                k = Sa[j][3]; aft = b <= X_KA + 1e-6; nose = k == 'k' and a > 8.6; m = C[{'k':'af', 'b':'hull', 'w':'white', 's':'band'}[k]]
                out = (n[0] * 0.3, 0, -1) if k == 'k' and aft else (1, 0, -1) if k == 'k' and j < 1 else (0.2, sg, -0.1) if k == 'k' else (n[0], sg * n[1], -0.15) if j < NH else (n[0], sg * n[1], 0.15)
                M.f([(q[0], sg * q[1], q[2]) for q in (Sa[j], Sb[j], Sb[j + 1], Sa[j + 1])], m, out, 5 if nose else {'k':1, 'b':1, 'w':3, 's':2}[k])
    # ---- inside: a wall and a deck for each part of her, a riser where one floor steps up to the next ----
    NS = {2:8, 1:3, 0:1}[Q]; parts = [('a', XA, WX0 + 0.02, lambda x: 0.0), ('s1', WX0 + 0.02, X_S1, house_y), ('s2', X_S1, X_S2, house_y), ('r', X_S2, XF, house_y)] if Q else [('a', XA, WX0 + 0.02, lambda x: 0.0), ('s1', WX0 + 0.02, X_S2, house_y), ('r', X_S2, XF, house_y)]
    def prof(part, x, yi, sg):
        e = V(S[sg][x][-1][:3]); W = [e] + [(fore(x, d) + V((0, 0, -u))) if part == 'r' else inn(x, u, d, sg) for u, d in in_rows(part, x, sg)]; o = W[-1]; D = []
        for i in range(1, NS + 1): y = lerp(o.y, min(o.y, yi), i / NS); D.append(V((o.x, y, o.z + (fcamb(y, o.y) if part == 'r' else dcamb(x, y) - dcamb(x, o.y) if part == 'a' else 0.0))))
        return W, D
    for sg in (1, -1):
        last = None
        for part, x0, x1, yi in parts:
            st = [x for x in xs if x0 - 1e-6 <= x <= x1 + 1e-6]; R = {}
            for x in st: R[x] = prof(part, x, yi(x) if x < WX1 - 0.013 else 0.0, sg)
            fx = round(WX1 - 0.012, 5)
            for a, b in zip(st, st[1:]):
                Wa, Da = R[a]; Wb, Db = R[b]
                if b == fx and part == 'r': Wb, Db = prof(part, b, 0.34, sg)                 # up to the house's front: its foot; forward of it the deck to the middle
                for A_, B_, m0 in ((Wa, Wb, 'white'), ([Wa[-1]] + Da, [Wb[-1]] + Db, 'deck')):
                    for j in range(len(A_) - 1):
                        n = nrm((a + b) / 2, 2.2); up = m0 == 'deck' or part == 'r' or (j <= 3 if hi else j == 0); M.f([(q[0], sg * q[1], q[2]) for q in (A_[j], B_[j], B_[j + 1], A_[j + 1])], C[m0], (0, 0, 1) if up else (-n[0], -sg * n[1], 0.4))
            x = st[0]
            if last:                                                               # the riser: between the lower floor's profile and this one's
                pa, pb = last, R[x]; lo = [p for p in pa[0]]; hi_ = [p for p in pb[0]]; yb = yi(x); o_ = pa[0][-1]; lo += [p for p in pa[1] if p.y > yb + 1e-4] + [V((x, yb, o_.z + dcamb(x, yb) - dcamb(x, o_.y)))] if part == 's1' else [pa[1][-1]]; hi_ += pb[1] if part == 'r' else [pb[1][-1]]; c = 0
                while c + 1 < min(len(lo), len(hi_)) and (lo[c + 1] - hi_[c + 1]).length < 1e-5: c += 1
                ring = [lo[c]] + lo[c + 1:] + list(reversed(hi_[c + 1:]))
                M.f([(p.x, sg * p.y, p.z) for p in ring], C['white'], (-1, 0, 0))
            last = R[st[-1]]
    return S

def nose_paint(M):
    """the stem's round nose: the paint lines carried round it"""
    k5 = lambda: [f for f in M.bm.faces if f[M.kind] == 5]
    for z0 in (Z_AF, Z_BT): g = k5(); bmesh.ops.bisect_plane(M.bm, geom=g + list({e for f in g for e in f.edges}) + list({v for f in g for v in f.verts}), dist=1e-6, plane_co=(XM, 0, z0), plane_no=V((-SLB, 0, 1)).normalized())
    for f in k5(): c = f.calc_center_median(); f.material_index = M.mi(C['hull' if c.z > paint_line(c.x, Z_BT) else 'boot' if c.z > paint_line(c.x, Z_AF) else 'af'])

def under_plates(M):
    """the topsides behind the mark's black plate are taken away: nobody sees them, and the game reads the paint under the lettering from the faces that lie
    there (vessel3d.js stripPaint)"""
    e = 0.006; x0, x1, h0, h1 = MARKS[0] + e, MARKS[1] - e, 1 - MARKS[3] + e, 1 - MARKS[2] - e; sh = [2.3 * inset(h) * ((x - 6.3) / (XF - 6.3)) ** 1.7 for x, h in ((x0, h0), (x1, h1))]; X0, X1 = x0 - sh[0], x1 - sh[1]; sl = (zs(x1) - zs(x0)) / (X1 - X0); zt = lambda x, h: zs(x0) + h + sl * (x - X0)
    near = lambda f, g=0.0: X0 - g < f.calc_center_median().x < X1 + g and zt(f.calc_center_median().x, h0) - g < f.calc_center_median().z < zt(f.calc_center_median().x, h1) + g and abs(f.calc_center_median().y) > WY + 0.06 and f.normal.y * f.calc_center_median().y > 0 and abs(f.normal.z) < 0.7
    for f in M.bm.faces: f.normal_update()
    for co, no in (((X0, 0, 0), (1, 0, 0)), ((X1, 0, 0), (1, 0, 0)), ((X0, 0, zs(x0) + h0), (-sl, 0, 1)), ((X0, 0, zs(x0) + h1), (-sl, 0, 1))):
        g = [f for f in M.bm.faces if near(f, 0.14)]; bmesh.ops.bisect_plane(M.bm, geom=g + list({e_ for f in g for e_ in f.edges}) + list({v for f in g for v in f.verts}), dist=1e-6, plane_co=co, plane_no=V(no).normalized())
    for f in M.bm.faces: f.normal_update()
    bmesh.ops.delete(M.bm, geom=[f for f in M.bm.faces if near(f)], context='FACES')


# ---------- the openings, and what sits on the outside ----------
def frame_at(x, z, sg):
    """a point on the outside, the way out, and two axes in the skin there: aft-forward and up"""
    p, n = outside(x, z, sg); u = V((0, 0, 1)).cross(n).normalized(); return p, n, u, n.cross(u).normalized()
def slot_list():
    """every freeing slot: its middle on the outside, the way out, two axes"""
    out = []
    for sg in (1, -1):
        for u in SLOT[2]:
            for x in SLOTS: out.append(frame_at(x, zs(x) - u, sg) + (sg, x))
            z = zs(0.05) - u; x = stern_x(SLOT_A, z); out.append(frame_at(x, z, sg) + (sg, x))
    return out
def slot_ring(g=0.0): return rr(0, 0, SLOT[0] + 2 * g, SLOT[1] + 2 * g, SLOT[1] / 2 + g - 0.001, 3)
def sport():
    """the setting port in the stern: its middle on the cap's outer edge, the way out aft, the way to port along the stern, how deep the bulwark is there"""
    ym = (SPORT[0] + SPORT[1]) / 2; h = cap(0.0) - zs(0.0); P = [top0(x_, h, 1) for x_ in [XR * (k / 200) ** 3 for k in range(201)]]; at = lambda y: next(a.lerp(b, (abs(y) - a.y) / max(1e-9, b.y - a.y)) for a, b in zip(P, P[1:]) if a.y <= abs(y) <= b.y)
    a, b = at(SPORT[0]), at(SPORT[1]); a = V((a.x, SPORT[0], a.z)); b = V((b.x, SPORT[1], b.z)); al = (b - a); al.z = 0; al = al.normalized(); return (a + b) / 2, V((-al.y, al.x, 0)), al, (b - a).length
def cutters():
    """the holes in the hull: the freeing slots through both skins, the portholes, the outlets, the setting port (origin, u, v, outline, half depth)"""
    dp = lambda p, n: 0.02 + (SKIN[0].ray_cast(p - n * 0.02, -n, 0.4)[3] or 0.10)                                             # (how thick the bulwark is there, as the hull lay whole)
    out = [(p - n * (dp(p, n) / 2), u, v, slot_ring(), dp(p, n) / 2 + 0.045) for p, n, u, v, sg, x in slot_list()]
    for sg in (1, -1):
        for x, h in PORTS: p, n, u, v = frame_at(x, zs(x) + h, sg); out.append((p, u, v, circle(PORT_R, 24), 0.03))
    for x, sg, h, r in OUTS: p, n, u, v = frame_at(x, WLE + h, sg); out.append((p, u, v, circle(r, 12), 0.04))
    c, n, al, w = sport(); zb = WLE + SPORT[2]; zt = cap(0.0) + 0.05; h = zt - zb; q = [(a, b if b < h / 2 - 0.04 else h / 2) for a, b in rr(0, 0, w, h, 0.05, 4)]; q = [p for i, p in enumerate(q) if p != q[i - 1]]
    out.append((V((c.x, c.y, (zt + zb) / 2)) - n * 0.03, al, V((0, 0, 1)), q, 0.16)); return out

SKIN = [None]

def rubber(A):
    """the black rubber fender over the joint between the hull and the deck's moulding, all the way round: a flat-bottomed D, its lengths joined"""
    P = thin_loop(H.sheer_line(0.0, 0.0, 0.025), {2:0.0012, 1:0.008, 0:0.018}[Q]); n = len(P); hw = FEND_H
    pr = [(-hw, -0.012), (-hw, 0.016), (-hw * 0.70, 0.029), (-hw * 0.30, 0.037), (hw * 0.30, 0.037), (hw * 0.70, 0.029), (hw, 0.016), (hw, -0.024)] if Q == 2 else [(-hw, -0.015), (-hw * 0.4, 0.036), (hw * 0.4, 0.036), (hw, -0.026)]
    R = []; O = []
    for i in range(n):
        t = (P[(i + 1) % n] - P[i - 1]); t.z = 0; o = V((-t.y, t.x, 0)).normalized(); o = o if o.dot(P[i] - V((min(9.0, max(1.5, P[i].x)), 0, 0))) > 0 else -o; O.append(o); R.append([A.v(P[i] + o * b + V((0, 0, a))) for a, b in pr])
    for i in range(n):
        j = (i + 1) % n
        for k in range(len(pr) - 1): da, db = pr[k + 1][0] - pr[k][0], pr[k + 1][1] - pr[k][1]; A.f([R[i][k], R[j][k], R[j][k + 1], R[i][k + 1]], C['rubber'], (O[i] + O[j]) * (da / 2) - V((0, 0, 1)) * db)
    if Q == 2:
        for i in [min(range(n), key=lambda k: (P[k] - V((x, sg * y_at(x, zs(x)), zs(x)))).length) for x in (1.6, 4.9, 8.1) for sg in (1, -1)]:              # the joints between its lengths, an aluminium saddle over each
            t = (P[(i + 1) % n] - P[i - 1]).normalized(); rows = [[A.v(P[i] + t * e + O[i] * (b + 0.0022) + V((0, 0, a * 1.03))) for a, b in pr[1:-1]] for e in (-0.016, 0.016)]
            for k in range(len(rows[0]) - 1): da, db = pr[k + 2][0] - pr[k + 1][0], pr[k + 2][1] - pr[k + 1][1]; A.f([rows[0][k], rows[1][k], rows[1][k + 1], rows[0][k + 1]], C['alu'], O[i] * da - V((0, 0, 1)) * db)

def hull_fittings(A):
    """what sits in and on the outside: the slots' linings, the portholes in their bolted aluminium frames, the outlets' flanges, the mark's black plates, the
    towing eye in the stem, the steel frame and the roller of the setting port"""
    c, n_, al, w = sport(); zb = WLE + SPORT[2]; up = V((0, 0, 1)); s = C['steel']
    if Q < 2:
        for p, n, u, v, sg, x in slot_list(): A.poly([p + n * 0.012 + u * a + v * b for a, b in rr(0, 0, SLOT[0], SLOT[1], 0.02, 1)], C['cabin'], n)
        if Q:
            for sg in (1, -1):
                for x, h in PORTS: p, n = topside(x, zs(x) + h, sg); lathe(A, p, n, [(-0.02, PORT_R + 0.03), (0.018, PORT_R + 0.03)], C['alu'], 10); lathe(A, p, n, [(0.0, PORT_R), (0.021, PORT_R)], C['cabin'], 10)
                skin_plate(A, Tops, MARKS, C['plate'], sg, n=4)
            abox(A, c.x - 0.03, c.x + 0.10, SPORT[0], SPORT[1], cap(0.0) - 0.01, cap(0.0) + 0.012, s)
        return
    hit = lambda w_, n, o, r: next((h[3] for h in [SKIN[0].ray_cast(w_ + n * o, -n, r)] if h[0]), None)                   # (the hull as it lay before the holes were cut)
    def on_(w_, n): d = hit(w_, n, 0.06, 0.12); return w_ if d is None else w_ + n * (0.06 - d)                               # on the skin, where the stern bends away
    for p, n, u, v, sg, x in slot_list():
        ring = [on_(p + u * a + v * b, n) for a, b in slot_ring()]; k = len(ring); q = [w_ - n * (0.018 + (hit(w_, n, -0.02, 0.4) or 0.102) + 0.003 + 0.002) for w_ in ring]
        for i in range(k): j = (i + 1) % k; mid = (ring[i] + ring[j]) / 2; r0, r1 = ring[i] - n * 0.012, ring[j] - n * 0.012; A.poly([ring[i] + n * 0.0008, ring[j] + n * 0.0008, r1, r0], C['hull'], p - mid); A.poly([r0, r1, q[j], q[i]], C['slot'], p - mid)      # (dark a finger in: what runs through it never dries)
        F.loft(A, [[on_(p + u * a + v * b, n) + n * o for a, b in slot_ring(g)] for o, g in ((-0.001, 0.016), (0.005, 0.010), (0.001, 0.0))], lambda i: C['hull'], cap0=False, cap1=False, out=lambda mid, cc: n)        # the moulded lip round it
    for sg in (1, -1):
        for x, h in PORTS:
            p, n, u, v = frame_at(x, zs(x) + h, sg); lathe(A, p, n, [(-0.012, PORT_R + 0.004), (0.002, PORT_R + 0.044), (0.010, PORT_R + 0.042), (0.013, PORT_R + 0.034), (0.013, PORT_R + 0.006), (0.006, PORT_R - 0.002), (-0.006, PORT_R - 0.010), (-0.012, PORT_R - 0.012)], [C['alu']] * 5 + [C['frame']] * 2, 30, caps=False)
            for i in range(10): a = math.pi * i / 5 + 0.3; q = p + n * 0.0125 + (u * math.cos(a) + v * math.sin(a)) * (PORT_R + 0.021); lathe(A, q, n, [(0, 0.0070), (0.004, 0.0065), (0.0055, 0.003)], C['galv'], 7)
            lathe(A, p, n, [(-0.009, PORT_R - 0.010), (-0.007, PORT_R * 0.5), (-0.006, 0.002)], C['screen'], 24, caps=False)
        skin_plate(A, Tops, MARKS, C['plate'], sg, screws=s)
    for x, sg, h, r in OUTS:
        rf = 0.013 if r < 0.028 else 0.020; p, n, u, v = frame_at(x, WLE + h, sg); tube(A, [p + n * 0.003 + u * a + v * b for a, b in circle(r - 0.001, 14)], -n, 0.05, C['dark'], C['black']); lathe(A, p - n * 0.002, n, [(0.0, r + rf), (0.006, r + rf), (0.010, r + rf * 0.5), (0.008, r - 0.001)], s, 18, caps=False)
    # the towing eye in the stem: a galvanized staple on its plate
    z = WLE + 0.62; x = stem_x(z); d = V((1, 0, -0.42)).normalized(); e = V((x, 0, z)); w2 = V((0.42, 0, 1)).normalized(); obb(A, e + d * 0.004, d * 0.006, V((0, 0.036, 0)), w2 * 0.085, C['galv'], 0.003); sweep(A, bend([e + w2 * 0.05, e + w2 * 0.05 + d * 0.085, e - w2 * 0.05 + d * 0.085, e - w2 * 0.05], 0.038, 5), 0.011, C['galv'], 10)
    # the setting port: a frame of stainless plate through the bulwark, its flange outside and in, the roller on its sill
    zt = cap(0.0) + 0.004; q = [(-w / 2, zt), (-w / 2, zb + 0.05)] + [(-w / 2 + 0.05 * (1 - math.cos(t)), zb + 0.05 * (1 - math.sin(t))) for t in (math.pi / 8, math.pi / 4, 3 * math.pi / 8)] + [(-w / 2 + 0.05, zb)]; q = q + [(-a, b) for a, b in reversed(q)]
    B = lambda a, b, o: V((c.x, c.y, b)) + al * a + n_ * o; o1, o0 = 0.0, -0.125; skin_ = lambda a, b: 0.5 - (SKIN[0].ray_cast(B(a, min(b, cap(0.0) - 0.02), 0.5), -n_, 0.7)[3] or 0.5)                  # (how far out the stern lies there: it falls out as it goes down, and it is bent athwartships)
    for (a0, b0), (a1, b1) in zip(q, q[1:]):
        A.poly([B(a0, b0, skin_(a0, b0) + 0.006), B(a1, b1, skin_(a1, b1) + 0.006), B(a1, b1, o0), B(a0, b0, o0)], s, V((0, 0, zb + 0.4)) + V((c.x, c.y, 0)) - (B(a0, b0, 0) + B(a1, b1, 0)) / 2)
    fl = 0.042; g = lambda a, b: (a + (fl if a > 0 else -fl) if abs(a) > w / 2 - 0.045 else a, b - (fl if b < zb + 0.045 else 0.0))
    for o, k in ((0.006, 1), (0.0, 0)):
        for (a0, b0), (a1, b1) in zip(q, q[1:]):
            (c0, d0), (c1, d1) = g(a0, b0), g(a1, b1); of = lambda a, b: skin_(a, b) + 0.006 if k else o0; A.poly([B(a0, b0, of(a0, b0)), B(a1, b1, of(a1, b1)), B(c1, d1, of(c1, d1)), B(c0, d0, of(c0, d0))], s, n_ if k else -n_)
    for a in (-w / 2 - fl / 2, w / 2 + fl / 2): obb(A, B(a, zt + 0.003, (o0 + 0.006) / 2), al * (fl / 2 + 0.004), n_ * 0.070, (0, 0, 0.003), s, 0.002)
    r = 0.030; m = B(0, zb + 0.020 + r, 0.022); lathe(A, m - al * (w / 2 - 0.022), al, [(0, 0.012), (0.012, 0.012), (0.012, r * 0.92), (0.020, r), (w - 0.064, r), (w - 0.056, r * 0.92), (w - 0.056, 0.012), (w - 0.044, 0.012)], [s, s, C['galv'], C['galv'], C['galv'], s, s], 20)
    for a in (-1, 1): obb(A, m + al * (a * (w / 2 - 0.013)), al * 0.004, n_ * 0.026, (0, 0, 0.040), s, 0.003)


# ---------- the wheelhouse: moulded walls with round-cornered panes in bolted aluminium frames, the brim, the two-leaved door aft; the helm ----------
Z_SOLE, Z_SILL, Z_HEAD, Z_ROOF = 0.86, 2.17, 2.76, 2.91         # over the sea: the sole, the front windows' sills and heads, the roof's underside
LEAN = 0.15                                                     # its front leans forward from the sill up
BRIM_O, BRIM_H = 0.15, 0.20                                     # the brim: how far its edge stands out from the walls, how high its face
BRIM_R = [0.07, 0.16, 0.16, 0.24, 0.24, 0.16, 0.16, 0.07]       # how round its corners are, in the plan's order
OVER = 0.30                                                     # the roof goes this far aft over the door
DOOR = (0.03, 0.69, 0.80, 2.60)                                 # the two-leaved door aft: y from, to; sill and head over the sea
RC = 0.06                                                       # the after corners are moulded round
def z_wh(): return WLE + Z_SOLE
def wh_z(): return WLE + Z_SOLE, WLE + Z_SILL, WLE + Z_HEAD, WLE + Z_ROOF
def lean(x, z): _, zs_, _, zr_ = wh_z(); return LEAN * ss(6.60, 7.25, x) * max(0.0, z - zs_) / (zr_ - zs_)
def corners():
    """the points round the after corner to port, from the side to the after wall (one bevel in the middle version, none afar)"""
    n = {2:3, 1:1, 0:0}[Q]; return [(WX0 + RC * (1 - math.sin(math.radians(90 * k / n))), WY - RC * (1 - math.cos(math.radians(90 * k / n)))) for k in range(n + 1)] if n else [(WX0, WY)]
def hplan(): c = corners(); return [(c[0][0], -WY)] + PLAN[1:7] + c + [(x, -y) for x, y in c[:0:-1]]
def aft_wall(): return 6 + len(corners())                       # the after wall's number, and how far to port its first point lies in from the full width
def aft_u(): return WY - corners()[-1][1]
def house(): z0, zs_, zh_, zr_ = wh_z(); return House(hplan(), z0, WZF if Q == 2 else z_deck(WX0) - 0.08, zs_, zh_, zr_, lean, 0.055)
def bays():
    _, a, b, _ = wh_z(); e = corners()[0][0] - WX0; k = aft_u(); L_ = 7.22 - WX0; s = ('win', 1.12, 1.52, a, b, 0.085); n = len(corners()) - 1; d = DOOR
    return [[('win', s[1] - e, s[2] - e, a, b, 0.085)], [('win', 0.080, 0.530, a, b, 0.085)], [('win', 0.070, 0.440, a, b, 0.085)], [('win', 0.080, 0.620, a, b, 0.085)], [('win', 0.070, 0.440, a, b, 0.085)], [('win', 0.080, 0.530, a, b, 0.085)], [('win', L_ - s[2], L_ - s[1], a, b, 0.085)]] + [None] * n + [
            [('win', WY - 1.03 - k, WY - 0.77 - k, a, b - 0.02, 0.080), ('door', WY - d[1] - k, WY - d[0] - k, WLE + d[2], WLE + d[3]), ('win', WY + 0.20 - k, WY + 0.62 - k, a, b - 0.02, 0.080)]] + [None] * n
def crown(x, y): _, _, _, zr_ = wh_z(); return zr_ + BRIM_H + 0.05 * (1 - min(1.0, (y / WY) ** 2))          # the roof's top
def roof_plan(z): return [(x + lean(x, z) - (OVER if x < WX0 + 0.01 else 0.0), y) for x, y in PLAN]

def pane_frame(A, h, i, w):
    """the aluminium frame bolted on round a pane: a flat ring with its edge broken, a bolt every eleven centimetres"""
    kind, u0, u1, za, zb, r = w; cu, cz, W, Z = (u0 + u1) / 2, (za + zb) / 2, u1 - u0, zb - za; n = h.nrm(i); m = C['alu']
    R = lambda g, d: [h.P(i, a, b, d) for a, b in rr(cu, cz, W + 2 * g, Z + 2 * g, r + g, 4)]
    F.loft(A, [R(0.044, 0.0005), R(0.041, -0.006), R(0.022, -0.006), R(0.018, -0.004)], lambda k: m, cap0=False, cap1=False, out=lambda mid, cc: n * 0.05 + (mid - cc).normalized() * 0.02)
    P = [V((a, b, 0)) for a, b in rr(cu, cz, W + 0.062, Z + 0.062, r + 0.031, 5)]; P.append(P[0]); _, at, l = stretch(P, 0, 0.1); k_ = max(8, round(l / 0.110))
    for k in range(k_): q = at(l * (k + 0.5) / k_); lathe(A, h.P(i, q.x, q.y, -0.0055), n, [(0, 0.0062), (0.0034, 0.0046)], C['galv'], 5)

def wheelhouse(A, G):
    hi = Q == 2; h = house(); z0, zs_, zh_, zr_ = wh_z(); c = dict(C, gasket=C['frame'], leaf=C['white'], lin=C['inner']); by = bays()
    windows(A, G, h, by, C['white'], C['inner'], C['frame'], C['glass'], hi, 0.24, zs_, nc=lambda i: 6 if 1 <= i <= 3 else 4)
    mould_roof(A, roof_plan(zr_), zr_, BRIM_H, 0.05, C['band'], C['white'], C['inner'], over=BRIM_O, r=BRIM_R, fine=hi, div=0.20 if hi else 0.0, rows=(0.90, 0.80, 0.68, 0.55, 0.42, 0.28, 0.13))
    if not hi:                                                  # a dark cabin behind the panes
        I = [tuple(h.P(i, 0.0, z0, 0.060)[:2]) for i in range(h.n)]; f = lambda p, z: (p[0] + lean(p[0], z) * (0.5 if z < zr_ else 1.0), p[1], z)
        for a, b in zip(I, I[1:] + I[:1]): A.poly([f(a, zs_ - 0.1), f(b, zs_ - 0.1), f(b, zr_), f(a, zr_)], C['cabin'], (b[1] - a[1], -(b[0] - a[0]), 0))
        x = WX0 + 0.006; A.poly([(x, y, WLE + z) for y, z in ((DOOR[0], DOOR[2]), (DOOR[1], DOOR[2]), (DOOR[1], DOOR[3]), (DOOR[0], DOOR[3]))], C['white'], (-1, 0, 0)); return
    for i, W in enumerate(by):
        for w in W or []:
            if w[0] == 'win': pane_frame(A, h, i, w)
    # where the walls meet the decks: the bead of white sealant over the joint, up over the steps with them
    W = [(WX0, DOOR[1] + 0.05)] + corners()[::-1] + [(lerp(WX0 + RC, 7.22, k / 24), WY) for k in range(1, 25)] + [PLAN[5], PLAN[4]]
    for sg in (1, -1):
        U = W if sg > 0 else [(WX0, -DOOR[0] + 0.05)] + W[1:]; pts = []
        for (x0, y0), (x1, y1) in zip(U, U[1:]):
            n = max(1, round(math.hypot(x1 - x0, y1 - y0) / 0.10))
            for k in range(n + (1 if (x1, y1) == U[-1] else 0)): x, y = lerp(x0, x1, k / n), lerp(y0, y1, k / n); pts.append(V((x, sg * y, (z_floor(x) if x < X_S2 else rdeck(min(x, WX1 - 0.02), abs(y))) + 0.002 + (dcamb(x, y) if x <= WX0 + 0.02 else 0))))
        P = []
        for a, b in zip(pts, pts[1:]):
            P.append(a)
            if abs(b.z - a.z) > 0.10: xs = min((WX0 + 0.02, X_S1, X_S2), key=lambda q: abs(q - (a.x + b.x) / 2)); P += [V((xs - 0.004, a.y, a.z)), V((xs - 0.004, b.y, b.z))]
        sweep(A, P + [pts[-1]], 0.012, C['white'], 6)
    # the rotating pane in the middle front window: its ring and belt cover, the motor at its hub, seen from both sides
    m = h.P(3, 0.35, (zs_ + zh_) / 2 + 0.01, 0.014); n = V((1, 0, -LEAN / (zr_ - zs_))).normalized()
    for sg in (1, -1): lathe(A, m, n * sg, [(0.001, 0.205), (0.010, 0.204), (0.016, 0.198), (0.016, 0.186), (0.010, 0.180), (0.002, 0.179)], C['alu'], 34, caps=False); lathe(A, m, n * sg, [(0.002, 0.034), (0.018, 0.033), (0.030 if sg > 0 else 0.055, 0.026), (0.034 if sg > 0 else 0.060, 0.010)], C['dark'], 16)
    # one flat stay straight up and down across it with the motor in its middle and the cable up along it (three spokes read as a steering wheel hanging in the pane)
    e = n.cross(V((0, 1, 0))).normalized(); e = e if e.z > 0 else -e; obb(A, m - n * 0.020, e * 0.196, V((0, 0.017, 0)), n * 0.0030, C['alu'], 0.0015); sweep(A, [m - n * 0.030 + e * 0.03, m - n * 0.028 + e * 0.12, m - n * 0.022 + e * 0.195, m - n * 0.016 + e * 0.235], 0.0045, C['black'], 5)
    wipers(A, h, [(2, 0.200, 0.108), (4, 0.310, 0.402)], c)
    flood(A, (WX1 + LEAN + 0.05, 0.0, zr_ - 0.100), (1, 0, -0.45), C, post=zr_ - 0.02, w=0.13, h=0.026)
    for y in (-0.86, 0.36): flood(A, (WX0 - 0.20, y, zr_ - 0.075), (-1, 0, -1.1), C, post=zr_ - 0.004, w=0.13, h=0.028)                       # the deck lights under the overhang aft
    # upright grab rails each side of the door and by the after corners, for the steps up to the side decks; a rail down each side under the windows
    for y in (-0.075, 0.785):
        za, zb = WLE + 1.32, WLE + 1.98; sweep(A, bend([(WX0, y, za), (WX0 - 0.060, y, za), (WX0 - 0.060, y, zb), (WX0, y, zb)], 0.04, 5), 0.0125, C['steel'], 10); [lathe(A, (WX0, y, z), (-1, 0, 0), [(-0.002, 0.027), (0.005, 0.026), (0.008, 0.013)], C['steel'], 14) for z in (za, zb)]
    for sg in (1, -1):
        z = zs_ - 0.125; y = WY + 0.055; x0, x1 = (6.44, 7.16) if sg > 0 else (6.90, 7.16); sweep(A, bend([(x0, sg * WY, z - 0.02), (x0, sg * y, z), (x1, sg * y, z), (x1, sg * WY, z - 0.02)], 0.05, 5), 0.0125, C['steel'], 10); [lathe(A, (x, sg * WY, z - 0.02), (0, sg, 0), [(-0.002, 0.027), (0.005, 0.026), (0.008, 0.013)], C['steel'], 14) for x in (x0, x1)]
        x = 5.72; za, zb = WLE + 1.75, WLE + 2.45; sweep(A, bend([(x, sg * WY, za), (x, sg * y, za), (x, sg * y, zb), (x, sg * WY, zb)], 0.04, 5), 0.0125, C['steel'], 10); [lathe(A, (x, sg * WY, z), (0, sg, 0), [(-0.002, 0.027), (0.005, 0.026), (0.008, 0.013)], C['steel'], 14) for z in (za, zb)]
    # by the door to starboard, where the man at the hauler stands: the box with the hauler's lever and its stop button, the engine room's switches, the cable glands
    q = V((WX0 - 0.055, -1.045, WLE + 1.90)); obb(A, q, (0.055, 0, 0), (0, 0.080, 0), (0, 0, 0.115), C['alu'], 0.008); obb(A, q + V((-0.0565, 0, 0)), (0.0015, 0, 0), (0, 0.070, 0), (0, 0, 0.104), C['check'], 0.001)
    lathe(A, q + V((-0.057, 0.034, 0.055)), (-1, 0, 0), [(0, 0.020), (0.006, 0.020), (0.008, 0.013), (0.022, 0.017), (0.027, 0.012)], [C['yellow'], C['yellow'], C['red'], C['red']], 16); lathe(A, q + V((-0.057, -0.032, 0.010)), (-1, 0, 0), [(0, 0.019), (0.014, 0.014)], C['rubber'], 14); sweep(A, [q + V((-0.066, -0.032, 0.010)), q + V((-0.125, -0.032, 0.040))], 0.006, C['steel'], 8); lathe(A, q + V((-0.122, -0.032, 0.038)), (-0.9, 0, 0.45), [(0, 0.008), (0.010, 0.016), (0.026, 0.016), (0.034, 0.007)], C['black'], 12)
    for y in (-0.03, 0.0, 0.03): sweep(A, bend([q + V((0.0, y, -0.112)), q + V((0.0, y, -0.20)), q + V((0.060, y, -0.26))], 0.04, 4), 0.009, C['black'], 8)
    for z, m_ in ((1.10, C['red']), (0.99, C['frame'])): p = V((WX0, -0.17, WLE + z)); obb(A, p - V((0.012, 0, 0)), (0.013, 0, 0), (0, 0.034, 0), (0, 0, 0.040), C['yellow'] if m_ is C['red'] else C['frame'], 0.005); lathe(A, p - V((0.025, 0, 0)), (-1, 0, 0), [(0, 0.017), (0.010, 0.015), (0.012, 0.006)], m_, 14)
    # the hank of green rope on its hook under the switches, clear of the ring buoy (every picture of her has one)
    p = V((WX0 - 0.012, -1.030, WLE + 1.49)); lathe(A, p + V((0.012, 0, 0)), (-1, 0, 0), [(0, 0.022), (0.006, 0.020), (0.008, 0.008), (0.075, 0.008), (0.078, 0.013)], C['steel'], 12)
    for k in range(8):
        r0, dz = 0.080 + 0.016 * hsh(k), 0.29 + 0.05 * hsh(k + 7); xo = 0.020 + 0.0085 * k; sweep(A, [p + V((0.012 - xo, r0 * math.sin(a) * (0.62 + 0.38 * ss(0.4, -0.6, math.cos(a))) + 0.012 * (hsh(k + 3) - 0.5), -dz / 2 + 0.012 + dz / 2 * math.cos(a))) for a in [2 * math.pi * j / 16 for j in range(16)]], 0.0085, C['green'], 5, closed=True)
    for j in range(4): z = -0.105 - 0.018 * j; sweep(A, [p + V((0.012 - 0.050 + 0.044 * math.cos(a), 0.058 * math.sin(a), z)) for a in [2 * math.pi * i / 14 for i in range(14)]], 0.0085, C['green'], 5, closed=True)

def back_door(A, G):
    """the door aft: two white leaves on strap hinges in an aluminium frame, dogs top and bottom, the lever, a hook on each to hold it open, the sill's
    plate; one step up inside"""
    if Q < 2: return
    h = house(); iw = aft_wall(); k = aft_u(); u0, u1 = WY - DOOR[1] - k, WY - DOOR[0] - k; za, zb = WLE + DOOR[2], WLE + DOOR[3]; al, w, s = C['alu'], C['white'], C['steel']; P = lambda u, z, d=0.0: h.P(iw, u, z, d); out = V((-1, 0, 0)); e = V((0, -1, 0)); up = V((0, 0, 1))
    for a, b in (((u0, za), (u0, zb)), ((u0, zb), (u1, zb)), ((u1, zb), (u1, za))):                                # the frame: an angle over the wall's edge
        d = (P(*b) - P(*a)).normalized(); o = V((0, d.z, -d.y)); mid = P((u0 + u1) / 2, (za + zb) / 2); m = (P(*a) + P(*b)) / 2; o = o if (m + o * 0.1 - mid).length > (m - mid).length else -o; l = (P(*b) - P(*a)).length / 2 + 0.030
        obb(A, m + o * 0.011 + out * 0.003, d * l, o * 0.020, out * 0.004, al, 0.002); obb(A, m - o * 0.004 - out * 0.026, d * (l - 0.034), o * 0.004, out * 0.028, al, 0.001)
    m = (P(u0, za) + P(u1, za)) / 2; hw = (u1 - u0) / 2; obb(A, m + V((0.012, 0, -0.004)), (0.060, 0, 0), (0, hw + 0.035, 0), (0, 0, 0.006), C['check'], 0.003)
    uc = (u0 + u1) / 2
    for j, (a, b) in enumerate(((u0 + 0.010, uc - 0.002), (uc + 0.002, u1 - 0.010))):
        c = (P(a, za + 0.012) + P(b, zb - 0.010)) / 2; hx, hz = (b - a) / 2, (zb - za - 0.022) / 2; R = lambda g, o: [c + e * p + up * q + out * o for p, q in rr(0, 0, 2 * (hx - g), 2 * (hz - g), 0.018, 3)]
        F.loft(A, [R(0.0, -0.034), R(0.0, 0.002), R(0.004, 0.006), R(0.040, 0.006), R(0.046, 0.001)], lambda i: w, cap0=True, cap1=True, out=lambda mid, cc: V((-1 if (mid - cc).x < 0 else 0.2, (mid - cc).y, (mid - cc).z)))
        hs = -1 if j == 0 else 1                                                                                    # the hinges at the outer edges
        for z in (za + 0.22, (za + zb) / 2, zb - 0.22):
            q = P(a if j == 0 else b, z) + out * 0.010; lathe(A, q - up * 0.045 + e * (hs * 0.012), up, [(0, 0.008), (0.002, 0.0095), (0.088, 0.0095), (0.090, 0.008)], s, 10); obb(A, q - e * (hs * 0.040) - out * 0.002, e * 0.042, out * 0.0022, up * 0.018, s, 0.001); [lathe(A, q - e * (hs * d_) + out * 0.0002, out, [(0, 0.005), (0.002, 0.004)], C['galv'], 6) for d_ in (0.030, 0.062)]
    q = P(uc + 0.050, (za + zb) / 2 - 0.02) + out * 0.006; obb(A, q + out * 0.004, e * 0.022, out * 0.004, up * 0.085, s, 0.004); lathe(A, q + up * 0.03, out, [(0.006, 0.013), (0.040, 0.011)], s, 12); obb(A, q + up * 0.03 + out * 0.040 + e * 0.052, e * 0.062, out * 0.006, up * 0.009, s, 0.004); lathe(A, q - up * 0.045 + out * 0.008, out, [(0, 0.011), (0.003, 0.010)], C['brass'], 12)
    for z in (zb - 0.42, za + 0.34): q = P(uc, z) + out * 0.006; lathe(A, q + e * 0.040, out, [(0, 0.018), (0.012, 0.016), (0.022, 0.012)], s, 12); obb(A, q + out * 0.022, e * 0.075, out * 0.004, up * 0.011, s, 0.003); obb(A, q - e * 0.055 + out * 0.010, e * 0.014, out * 0.010, up * 0.020, s, 0.003)      # the dogs across the joint
    z0 = z_wh(); q = P(uc - 0.10, zb - 0.27) + out * 0.0068; A.poly([q + e * a + up * b for a, b in ((-0.060, -0.042), (0.060, -0.042), (0.060, 0.042), (-0.060, 0.042))], C['yellow'], out); [A.poly([q + out * 0.0004 + e * a + up * (b + d_) for a, b in ((-0.045, -0.004), (0.045 - 0.02 * i, -0.004), (0.045 - 0.02 * i, 0.004), (-0.045, 0.004))], C['dark'], out) for i, d_ in enumerate((0.018, 0.0, -0.018))]          # the yellow notice

# ---------- the helm to starboard ----------
SKIP = (6.80, -0.48); SEAT = (6.34, -0.48)                      # where the skipper stands; the seat
WHEEL_R = 0.20; HX_, HY_ = 1.35, 0.14                           # the helm's own frame: 1.35 forward of and 0.14 inboard of the plastsjark's
def wheel_c(): return V((7.225, -0.480, z_wh() + 0.905))        # the wheel, in the middle before him
CON = (7.315, 7.62)                                             # the console's after face; where its top ends under the shelf
def pan(u, v, o=0.0):
    """on the instrument panel over the wheel: u across (y), v up its slope from its foot, o off it"""
    a = V((7.355, 0, z_wh() + 0.875)); d = V((0.165, 0, 0.235)).normalized(); n = V((-d.z, 0, d.x)); return a + d * v + n * o + V((0, u, 0)), d, n
SCRN = [((7.500, 0.055, 1.165), 0.150, 0.104), ((7.505, -0.800, 1.160), 0.106, 0.084)]                              # the plotter inboard and the sounder outboard of the panel: the middle of each (z over the sole), half its width and height
def scr_at(k):
    c, w, h = SCRN[k]; c = V((c[0], c[1], c[2] + z_wh())); eye = V((SKIP[0], SKIP[1], z_wh() + 1.60)); f = (eye - c); f.z *= 0.72; f = f.normalized(); r = f.cross(V((0, 0, 1))).normalized(); return c, f, r.cross(f).normalized() * 1.0, w, h
def _up(u): return u if u.z > 0 else -u
def plot_face(o): c, f, u, w, h = scr_at(0); return face(c + _up(u) * 0.012, f, _up(u), w - 0.028, h - 0.026, o)
def vhf_c(): return V((7.30, -0.420, wh_z()[3] - 0.105)), V((-0.94, 0.0, -0.34)).normalized()                       # the radio hangs under the roof before him
def vhf_up(): _, f = vhf_c(); return f.cross(V((0, 0, 1)).cross(f))
def vhf_face(o): c, f = vhf_c(); return face(c, f, vhf_up(), 0.043, 0.020, o)
def fx(y, d=0.062):
    """the front's inside in plan at y, d in from its outside under the windows"""
    a = abs(y); return WX1 - d if a < 0.35 else lerp(WX1 - d, 7.68 - d, (a - 0.35) / 0.47) if a < 0.82 else lerp(7.68 - d, 7.22 - d * 0.6, (a - 0.82) / 0.40)

def mfd(A, k, m_screen):
    """a chart plotter or a sounder: the case with its rounded edge, the screen, the keys along its foot, the yoke under it"""
    c, f, u, w, h = scr_at(k); u = _up(u); r = u.cross(f); R = lambda g, o: [c + r * a + u * b + f * o for a, b in rr(0, 0, 2 * (w - g), 2 * (h - g), 0.016, 3)]
    F.loft(A, [R(0.012, -0.055), R(0.004, -0.040), R(0.0, -0.010), R(0.002, 0.0), R(0.008, 0.003)], lambda i: C['bezel'], cap0=True, cap1=True); A.poly(face(c + u * 0.012, f, u, w - 0.028, h - 0.026, 0.0050), m_screen, f)
    for i in range(7): p = c + r * (lerp(-w + 0.045, w - 0.045, i / 6)) - u * (h - 0.016) + f * 0.0042; obb(A, p, r * 0.008, u * 0.0042, f * 0.0014, C['switch'], 0.001)
    y0, y1 = [c + r * (s * (w + 0.007)) for s in (-1, 1)]
    for p in (y0, y1): lathe(A, p - r * 0.004 - f * 0.025, r, [(-0.006, 0.012), (0.012, 0.012), (0.014, 0.009)], C['black'], 10)
    b = c - u * (h + 0.022) - f * 0.025; sweep(A, bend([y0 - f * 0.025, y0 - u * (h + 0.022) - f * 0.025, y1 - u * (h + 0.022) - f * 0.025, y1 - f * 0.025], 0.02, 3), 0.006, C['black'], prof=[(-0.012, -0.002), (0.012, -0.002), (0.012, 0.002), (-0.012, 0.002)], up=f); return b

ZSH = 1.115                                                     # the shelf under the front windows, over the sole
def helm(A, G):
    """the console with its wooden edges, the wheel in the middle before the skipper, over it the wood-faced instrument panel with its black gauge plates and the
    breakers' green lights, a screen on each side of it, the two levers, the compass between its posts on the shelf, the radio under the roof"""
    z0, zs_, zh_, zr_ = wh_z(); w, wd = C['inner'], C['wood']; hi = Q == 2; up = V((0, 0, 1))
    if not hi: return
    xa, xb = CON; y0, y1 = -0.985, 0.225; zt = z0 + 0.84
    A.poly([(xa, y0, z0 + 0.09), (xa, y1, z0 + 0.09), (xa, y1, zt), (xa, y0, zt)], w, (-1, 0, 0)); A.poly([(xa + 0.05, y0, z0), (xa + 0.05, y1, z0), (xa + 0.05, y1, z0 + 0.09), (xa + 0.05, y0, z0 + 0.09)], C['dark'], (-1, 0, 0)); A.poly([(xa, y0, z0 + 0.09), (xa, y1, z0 + 0.09), (xa + 0.05, y1, z0 + 0.09), (xa + 0.05, y0, z0 + 0.09)], w, (0, 0, -1))
    A.poly([(xa, y1, z0 + 0.09), (fx(y1), y1, z0 + 0.09), (fx(y1), y1, zt), (xa, y1, zt)], w, (0, 1, 0)); T = [(xa - 0.012, y0), (xa - 0.012, y1 + 0.012), (fx(y1), y1 + 0.012), (fx(-0.82), -0.82), (fx(y0), y0)]
    for z, d in ((zt + 0.016, 1), (zt - 0.006, -1)): A.poly([(x, y, z) for x, y in T], wd, (0, 0, d))
    for a, b in zip(T, T[1:] + T[:1]): A.poly([(a[0], a[1], zt - 0.006), (b[0], b[1], zt - 0.006), (b[0], b[1], zt + 0.016), (a[0], a[1], zt + 0.016)], wd, (-(b[1] - a[1]), b[0] - a[0], 0))
    sweep(A, [(xa - 0.012, y0, zt + 0.018), (xa - 0.012, y1 + 0.006, zt + 0.018)], 0.010, wd, 8); sweep(A, [(xa - 0.003, y1 + 0.003, z0 + 0.09), (xa - 0.003, y1 + 0.003, zt)], 0.014, wd, 8)
    zsh = z0 + ZSH; Y = [-1.10, -0.82, -0.35, 0.35, 0.82, 1.10]; ya = lambda y: fx(y) - (0.19 if abs(y) < 0.4 else 0.15 if abs(y) < 0.9 else 0.06)
    for a, b in zip(Y, Y[1:]):
        for z, d in ((zsh, 1), (zsh - 0.022, -1)): A.poly([(ya(a), a, z), (ya(b), b, z), (fx(b), b, z), (fx(a), a, z)], wd, (0, 0, d))
        A.poly([(ya(a), a, zsh), (ya(b), b, zsh), (ya(b), b, zsh - 0.022), (ya(a), a, zsh - 0.022)], wd, (-1, 0, 0)); sweep(A, [(ya(a) - 0.002, a, zsh + 0.004), (ya(b) - 0.002, b, zsh + 0.004)], 0.009, wd, 8)
        A.poly([(fx(a) - 0.002, a, z0), (fx(b) - 0.002, b, z0), (fx(b) - 0.002, b, zsh), (fx(a) - 0.002, a, zsh)], w, (-1, 0, 0))                                      # the bulkhead under the windows
    # the panel: a wood-faced box over the console, three black gauge plates, the breakers' board with its green lights, the alarm lamps and the start key
    u0, u1, L_ = -0.690, -0.120, 0.285; b = 0.010; q = [pan(u, v)[0] for u, v in ((u1, 0), (u0, 0), (u0, L_), (u1, L_))]; _, d, n = pan(0, 0); A.poly([p + n * b for p in q], C['grain'], n)
    for i in range(4): a, e = q[i], q[(i + 1) % 4]; A.poly([a + n * b, e + n * b, e - n * 0.004, a - n * 0.004], wd, (a + e) / 2 - sum(q, V()) / 4)
    xk = 7.60; sweep(A, [p + n * (b + 0.001) for p in q], 0.0075, wd, 6, closed=True)
    for u, sg in ((u0, -1), (u1, 1)): A.poly([(q[0].x, u, q[0].z - 0.02), (q[3].x, u, q[3].z), (xk, u, q[3].z), (xk, u, q[0].z - 0.02)], C['grain'], (0, sg, 0))
    A.poly([(q[3].x, u0, q[3].z), (q[3].x, u1, q[3].z), (xk, u1, q[3].z), (xk, u0, q[3].z)], C['grain'], (0, 0, 1)); A.poly([(q[0].x, u0, q[0].z - 0.02), (q[0].x, u1, q[0].z - 0.02), (q[0].x, u1, q[0].z), (q[0].x, u0, q[0].z)], C['grain'], (-1, 0, 0))
    def plate_(ua, ub, va, vb, m): c0 = [pan(u, v, b)[0] for u, v in ((ub, va), (ua, va), (ua, vb), (ub, vb))]; F.loft(A, [c0, [p + n * 0.004 for p in c0]], lambda i: m, cap0=False, cap1=True, out=lambda mid, cc: mid - cc + n * 0.02)
    plate_(-0.672, -0.492, 0.090, 0.272, C['black']); plate_(-0.480, -0.340, 0.090, 0.272, C['black']); plate_(-0.328, -0.138, 0.090, 0.272, C['dark'])
    for u, v, R, nd in ((-0.624, 0.226, 0.031, 145), (-0.539, 0.226, 0.031, 100), (-0.624, 0.137, 0.031, 120), (-0.539, 0.137, 0.031, 82), (-0.410, 0.198, 0.052, 158)): gauge(A, pan(u, v, b + 0.004)[0], n, d, R, C, nd)
    for i in range(4): lathe(A, pan(-0.455 + 0.030 * i, 0.112, b + 0.004)[0], n, [(0, 0.0075), (0.004, 0.0065)], C['lampG'] if i != 1 else C['lampR'], 10)
    for r, k in ((0.118, 5), (0.176, 5)): switches(A, lambda u, r=r: pan(u, r, b + 0.004)[0], n, d, [lerp(-0.304, -0.162, i / (k - 1)) for i in range(k)], C, on=lambda i, r=r: (i * 7 + int(r * 100)) % 5 != 2)
    for k in range(8): p = pan(lerp(-0.306, -0.160, k / 7), 0.243, b + 0.004)[0]; lathe(A, p, n, [(0, 0.007), (0.007, 0.006), (0.009, 0.004)], C['switch'], 8)
    g = pan(-0.640, 0.045, b)[0]; lathe(A, g, n, [(0, 0.018), (0.004, 0.018), (0.008, 0.013), (0.014, 0.012), (0.017, 0.006)], [C['chrome'], C['chrome'], C['lampR'], C['lampR']], 16); g = pan(-0.575, 0.045, b)[0]; lathe(A, g, n, [(0, 0.014), (0.006, 0.013), (0.008, 0.005)], C['chrome'], 14); obb(A, g + n * 0.016, V((0, 0.0025, 0)), d * 0.010, n * 0.011, C['chrome'], 0.001); sweep(A, [g + n * 0.026, g + n * 0.020 - d * 0.02, g + n * 0.012 - d * 0.040], 0.0028, C['yellow'], 5)
    for u in (-0.30, -0.24, -0.18): lathe(A, pan(u, 0.045, b)[0], n, [(0, 0.013), (0.004, 0.013), (0.006, 0.010), (0.016, 0.009), (0.018, 0.004)], C['black'], 12)
    # the screens on their feet, turned to him; their cables
    for k in (0, 1): s = mfd(A, k, C['screen']); t = V((s.x + 0.015, s.y, zt + 0.016)); lathe(A, t, (s - t), [(0, 0.045), (0.006, 0.043), (0.010, 0.016), (max(0.012, (s - t).length), 0.016)], C['black'], 14); sweep(A, bend([s + V((0.04, 0.02, 0.03)), s + V((0.075, 0.03, -0.02)), V((s.x + 0.09, s.y + 0.05, zt + 0.06)), V((s.x + 0.09, s.y + 0.06, zt + 0.014))], 0.03, 4), 0.005, C['black'], 6)
    # the radio under the roof with its handset; the autopilot on the shelf outboard; the compass between its two posts; the charts to port, a mug
    vc, vf = vhf_c(); vhf_set(A, vc, vf, vhf_up(), C, 0.084, 0.030, 0.034, hang=zr_ - 0.006, mic=-1); A.poly(vhf_face(0.0355), C['screen'], vf)
    ap, af = V((7.475, -0.945, zt + 0.052)), V((-0.90, 0.35, 0.34)).normalized(); s2 = V((0, 0, 1)).cross(af).normalized(); u2 = af.cross(s2); obb(A, ap, af * 0.024, s2 * 0.066, u2 * 0.034, C['dark'], 0.006); A.poly(face(ap - s2 * 0.014, af, u2, 0.030, 0.013, 0.0246), C['dial'], af); lathe(A, ap + af * 0.024 + s2 * 0.044, af, [(0, 0.015), (0.012, 0.013), (0.014, 0.009)], C['black'], 16)
    cb = V((7.735, -0.480, zsh)); lathe(A, cb, up, [(0, 0.075), (0.008, 0.074), (0.012, 0.030)], wd, 20); lathe(A, cb + up * 0.045, up, [(0, 0.030), (0.010, 0.050), (0.040, 0.056), (0.046, 0.056), (0.050, 0.050)], C['dark'], 20); lathe(A, cb + up * 0.095, up, [(0.0, 0.050), (0.012, 0.046), (0.024, 0.035), (0.031, 0.018), (0.033, 0.003)], C['screen'], 20)
    for y in (-0.078, 0.078): sweep(A, [cb + V((0, y, 0)), cb + V((0, y, 0.135))], 0.0065, C['brass'], 8); lathe(A, cb + V((0, y, 0.085)), (0, -1 if y > 0 else 1, 0), [(0, 0.008), (0.024, 0.006)], C['brass'], 8); lathe(A, cb + V((0, y, 0.135)), up, [(-0.004, 0.008), (0.004, 0.009), (0.010, 0.004)], C['brass'], 8)
    for k, (a, dz) in enumerate(((0.10, 0.0), (0.02, 0.006))): c = V((7.72, 0.10, zsh + 0.003 + dz)); t = V((math.cos(a), math.sin(a), 0)); w_ = V((-t.y, t.x, 0)); obb(A, c, t * 0.060, w_ * 0.17, (0, 0, 0.003), C['board'], 0.001)
    g = V((7.62, 0.60, zsh)); lathe(A, g, up, [(0, 0.036), (0.004, 0.039), (0.088, 0.040), (0.090, 0.037), (0.012, 0.034), (0.011, 0.001)], C['board'], 18); F.atorus(A, g + V((0, 0.046, 0.046)), (1, 0, 0), 0.022, 0.005, lambda a: C['board'], seg=14, rseg=6)
    # the wheel, the levers on the console's top to starboard, the bow thruster's little lever
    wc = wheel_c(); ax = V((-1.0, 0, 0.20)).normalized(); spoke_wheel(A, wc, ax, WHEEL_R, C, 6, 0.0); sweep(A, [wc - ax * 0.02, V((xa + 0.02, wc.y, wc.z - 0.028))], 0.022, C['steel'], 12); lathe(A, (xa - 0.002, wc.y, wc.z - 0.022), (-1, 0, 0.2), [(0, 0.060), (0.010, 0.056), (0.016, 0.034)], C['dark'], 18)
    t = V((xa + 0.055, -0.775, zt + 0.016)); rbox(A, t.x - 0.050, t.x + 0.050, t.y - 0.055, t.y + 0.055, t.z - 0.002, t.z + 0.030, C['steel'], 0.008)
    for y, a, m in ((-0.024, 1.15, C['red']), (0.024, 1.75, C['black'])): p = t + V((0, y, 0.026)); e2 = V((-math.cos(a), 0, math.sin(a))); lathe(A, p - V((0, 0.010, -0.004)), (0, 1, 0), [(0, 0.024), (0.020, 0.024)], C['chrome'], 16); sweep(A, [p, p + e2 * 0.125], 0.0058, C['chrome'], 8); lathe(A, p + e2 * 0.12, e2, [(0, 0.009), (0.010, 0.018), (0.028, 0.018), (0.037, 0.008)], m, 12)
    rbox(A, xa - 0.012, xa + 0.002, -0.60, -0.14, z0 + 0.16, z0 + 0.62, wd, 0.005); lathe(A, (xa - 0.012, -0.19, z0 + 0.42), (-1, 0, 0), [(0, 0.008), (0.012, 0.007), (0.016, 0.013), (0.022, 0.010)], C['brass'], 12)

def quilt(A, a, b, z0, z1, n, m, k=0.165, h=0.012):
    """a padded lining sewn in squares on a wall between the points a and b in plan, facing n"""
    a, b, n = V((a[0], a[1], 0)), V((b[0], b[1], 0)), V(n); U, W = max(1, round((b - a).length / k)), max(1, round((z1 - z0) / k)); P = lambda u, w, o: a.lerp(b, u / U) + V((0, 0, lerp(z0, z1, w / W))) + n * o
    g = [[A.v(P(u, w, 0.002)) for w in range(W + 1)] for u in range(U + 1)]
    for u in range(U):
        for w in range(W):
            c = A.v(P(u + 0.5, w + 0.5, h)); q = [g[u][w], g[u + 1][w], g[u + 1][w + 1], g[u][w + 1]]
            for i in range(4): A.f([q[i], q[(i + 1) % 4], c], m, n)
def room(A, G):
    """what is seen of the room itself: the sole, the seat, the padded walls, the bench and the table to port, the breaker cabinet of varnished wood, the companion
    down to the forecabin, the lamp overhead"""
    if not Q: return
    z0, zs_, zh_, zr_ = wh_z(); w, wd = C['inner'], C['wood']; I = house().inner(); A.poly([(x, y, z0) for x, y in I], C['sole'], (0, 0, 1)); xb0, xb1, yb0 = 6.02, 7.06, 0.74; yw = WY - 0.057
    if Q == 1:
        # the game takes its deck map and what a limb can hit from this middle version (vessel3d.js deckMap): the sole, the bench, the seat, the console, the bulkhead
        for x0, x1, y0, y1, za, zb, m in ((xb0, xb1, yb0 + 0.02, yw, 0.002, 0.36, wd), (xb0, xb1, yb0, yw, 0.361, 0.455, C['quilt']), (xb0, xb1, yw - 0.075, yw - 0.004, 0.462, 0.92, C['quilt']), (SEAT[0] - 0.05, SEAT[0] + 0.05, SEAT[1] - 0.05, SEAT[1] + 0.05, 0.002, 0.62, C['steel']),
                                          (SEAT[0] - 0.21, SEAT[0] + 0.21, SEAT[1] - 0.22, SEAT[1] + 0.22, 0.62, 0.72, C['cush']), (CON[0], 7.55, -0.985, 0.225, 0.002, 0.84, w), (7.59, 7.625, 0.31, 0.79, 0.002, 1.09, wd)): rbox(A, x0, x1, y0, y1, z0 + za, z0 + zb, m, 0)
        return
    F.helm_seat(A, (SEAT[0], SEAT[1], z0), (1, 0, 0), 0.74, C['steel'], C['cush'])
    # the padded lining under the windows: down the port side, on the after wall each side of the door
    zq = zs_ - 0.075; quilt(A, (WX0 + 0.12, yw), (7.18, yw), z0 + 0.08, zq, (0, -1, 0), C['quilt']); quilt(A, (WX0 + 0.12, -yw), (7.18, -yw), z0 + 0.08, zq, (0, 1, 0), C['quilt'])
    for ya, yb in ((-1.10, DOOR[0] - 0.05), (DOOR[1] + 0.05, 1.10)): quilt(A, (WX0 + 0.057, ya), (WX0 + 0.057, yb), z0 + 0.08, zq, (1, 0, 0), C['quilt'])
    # the bench along the port side with its cushions, the back against the wall, a table that folds down before it
    rbox(A, xb0, xb1, yb0 + 0.02, yw - 0.013, z0 + 0.002, z0 + 0.36, wd, 0.008)
    for k in range(2):
        a, b = lerp(xb0, xb1, k / 2) + 0.006, lerp(xb0, xb1, (k + 1) / 2) - 0.006; F.loft(A, [[(x, y, z0 + 0.36 + dz) for x, y in rrect((a + b) / 2, (yb0 + yw - 0.013) / 2, b - a - g, yw - 0.013 - yb0 - g, 0.05, 4)] for dz, g in ((0.001, 0.02), (0.012, 0.0), (0.070, 0.0), (0.090, 0.030), (0.095, 0.09))], lambda i: C['quilt'], cap0=False, cap1=True)
        F.loft(A, [[(x, yw - 0.009 - dz, z) for x, z in rr((a + b) / 2, z0 + 0.70, b - a - g, 0.40 - g, 0.05, 4)] for dz, g in ((0.0, 0.02), (0.012, 0.0), (0.045, 0.0), (0.060, 0.030), (0.064, 0.09))], lambda i: C['quilt'], cap0=False, cap1=True)
    # the cabinet of varnished wood on the after wall to starboard with the main breakers; the companion's opening forward to port, its ladder's top and the hatch over it
    x = WX0 + 0.075; rbox(A, x, x + 0.10, -1.02, -0.66, zs_ - 0.62, zs_ - 0.10, wd, 0.006); obb(A, (x + 0.103, -0.84, zs_ - 0.36), (0.003, 0, 0), (0, 0.150, 0), (0, 0, 0.215), C['black'], 0.002)
    for r in range(4): switches(A, lambda u, r=r: V((x + 0.102, u, zs_ - 0.225 - 0.085 * r)), (1, 0, 0), up=(0, 0, 1), us=[lerp(-0.96, -0.72, i / 6) for i in range(7)], C=C, on=lambda i, r=r: (i * 5 + r) % 4 != 1)
    xf = 7.605; ya, yb = 0.31, 0.79; F.loft(A, [[(x, y, z) for x, y in ((xf, ya), (7.800, ya), (7.800, 0.40), (7.635, yb), (xf, yb))] for z in (z0 + 0.004, z0 + ZSH - 0.03)], lambda i: wd, cap0=False, cap1=True);      # (its box follows the corner of the front)
    rbox(A, xf - 0.016, xf, ya + 0.02, yb - 0.02, z0 + 0.03, z0 + ZSH - 0.06, wd, 0.004); A.poly([(xf - 0.0172, y, z) for y, z in ((ya + 0.08, z0 + 0.16), (yb - 0.08, z0 + 0.16), (yb - 0.08, z0 + 0.92), (ya + 0.08, z0 + 0.92))], C['curtain'], (-1, 0, 0)); lathe(A, (xf - 0.016, ya + 0.055, z0 + 0.60), (-1, 0, 0), [(0, 0.007), (0.010, 0.006), (0.014, 0.011), (0.020, 0.008)], C['brass'], 10)
    # overhead: a rail to hold on to, the dome light, the clock over the middle pane
    sweep(A, bend([(6.10, 0.10, zr_), (6.10, 0.10, zr_ - 0.07), (7.20, 0.10, zr_ - 0.07), (7.20, 0.10, zr_)], 0.05, 5), 0.012, C['steel'], 10); lathe(A, (6.45, -0.22, zr_ - 0.002), (0, 0, -1), [(0, 0.085), (0.014, 0.085), (0.026, 0.074), (0.034, 0.045), (0.036, 0.004)], [C['steel'], C['lens'], C['lens'], C['lens']], 20)
    zc = (zh_ + zr_) / 2 + 0.005; xc = WX1 + LEAN * (zc - zs_) / (zr_ - zs_) - 0.060; lathe(A, (xc, 0.0, zc), (-1, 0, -0.1), [(-0.015, 0.060), (0.018, 0.060), (0.024, 0.052), (0.018, 0.049), (0.018, 0.0004)], [C['brass']] * 3 + [C['mark']], 22); [sweep(A, [(xc - 0.0195, 0.0, zc), (xc - 0.0195, l * math.cos(a), zc + l * math.sin(a))], 0.0018, C['black'], 4) for a, l in ((0.6, 0.038), (2.4, 0.026))]

def lamp_z(): _, _, zh_, zr_ = wh_z(); return (zh_ + zr_) / 2 + 0.008
LAMP_X = 7.14
def side_lights(A):
    """the side lights on the house's sides under the brim, red to port and green to starboard, each on its board"""
    if not Q: return
    for sg, m in ((1, C['lampR']), (-1, C['lampG'])): F.side_lantern(A, V((LAMP_X, sg * (WY + 0.068), lamp_z())), (1, 0, 0), (0, sg, 0), m, C['frame'], C['black'])


# ---------- on deck ----------
HOLD = (2.40, 4.00, -0.66, 0.66); HC = (HOLD[0] + HOLD[1]) / 2                          # the hold's hatch: x from, to; y from, to
HATCH_H = 0.30                                                                          # its lid's top over the deck
HATCH_F = (8.28, 8.84, -0.28, 0.28)                                                     # the forecabin's hatch in the foredeck
FIL = 5.12                                                                              # the fuel filler in the deck to port
POLE = 0.24                                                                             # the flagstaff on the port quarter (its station)
LAD = 0.785; LAD_W = 0.150                                                              # the boarding ladder on the stern to port: its middle, half its width
RLX = 0.045                                                                             # the bow roller's middle before the stem
WIND = 9.12                                                                             # the anchor winch
CAPSTAN = (5.22, -0.46)                                                                 # the old hydraulic capstan before the wheelhouse's after wall
EXH = (5.385, 1.175)                                                                    # the engine's exhaust: up along the after wall to port of the door
JIG = [(1, 0.70), (-1, 4.55), (-1, 0.80), (1, 5.05)]                                    # the jigging places on the rails (the game's order; 1 starboard)
JGAP = 0.30                                                                             # the rail stops this far each side of one
def cap_at(x, sg=1, d=0.050): p = inn(x, 0.0, d, sg); return V((p.x, sg * p.y, p.z + 0.001))
def dkp(x, y, o=0.0): return V((x, y, ddeck(x, y) + o))
def gunwale_y(x, sg=-1): return inn(x, 0.0, 0.050, sg).y      # where things stand on the bulwark's cap
def fore_line():
    """the foredeck rail's foot from the break to port, round the bow, back to starboard: a hand in from the deck's rounded edge"""
    d = 0.150; f = lambda x: fore(x, d); h = [f(5.66 + (9.55 - 5.66) * k / 26) for k in range(27)]
    for p, x in zip(h, [5.66 + (9.55 - 5.66) * k / 26 for k in range(27)]): p.z = z_floor(x) if x < X_S2 else rdeck(x, p.y)
    h = [V((p.x, p.y, rdeck(max(p.x, X_S2 + 0.001), p.y))) for p in h if p.x >= X_S2 + 0.03]; a, b = h[-2], h[-1]; t = (b - a).normalized(); e = V((10.02, 0, rdeck(10.0, 0))); c = b + t * ((e.x - b.x) / max(0.2, t.x)); c.z = e.z
    h += [bez((b, c, e), k / 8) for k in range(1, 9)]; return h + [V((p.x, -p.y, p.z)) for p in reversed(h[:-1])]
def aft_runs():
    """the low rail on the bulwark's cap, in the lengths the work leaves of it: [[feet]] (gaps at the jigging places, the hauler's waist, the tower,
    the setting port, the ladder)"""
    def run(sg, a, b, n): return [cap_at(lerp(a, b, k / n), sg, 0.055) for k in range(n + 1)]
    out = [run(1, TWR[1] + 0.12, 4.55 - JGAP, 10), run(-1, 0.70 + JGAP, 3.42, 12)]
    y0 = LAD + LAD_W + 0.10; s0 = stern_x(min(y0, 1.6), zs(0.0)); return out + [[cap_at(s0 + (0.42 - s0) * k / 6, 1, 0.055) for k in range(7)], [cap_at(stern_x(abs(SPORT[0]) + 0.10, zs(0.0)) + (0.40 - stern_x(abs(SPORT[0]) + 0.10, zs(0.0))) * k / 6, -1, 0.055) for k in range(7)]]

def rails(A):
    """the aluminium tube rails: one tube round the foredeck 36 cm over it, its after ends down on the step; a low one on the bulwark's cap aft"""
    L_ = fore_line(); _, at, l = stretch(L_, 0, 0.1); g = C['alu']; hi = Q == 2; h = 0.36; up = V((0, 0, 1)); a0 = 0.16; n = 44 if hi else 16 if Q else 7
    T = [at(0.0)] + [at(a0 + (l - 2 * a0) * k / n) + up * h for k in range(n + 1)] + [at(l)]; sweep(A, bend(T, 0.14, 6) if hi else T, 0.0190, g, 12 if hi else 4)
    if not Q: return
    for k in range(1, 9):
        p = at(lerp(a0 + 0.12, l - a0 - 0.12, (k - 0.5) / 8)); sweep(A, [p, p + up * h], 0.0155, g, 10 if hi else 3)
        if hi: foot(A, p, 0.036, g); [lathe(A, p + V((0.026 * math.cos(q), 0.026 * math.sin(q), 0.005)), up, [(0, 0.005), (0.0025, 0.004)], C['steel'], 6) for q in (0.5, 2.6, 4.7)]
    if hi: [foot(A, at(q), 0.036, g) for q in (0.0, l)]
    for P in aft_runs():
        _, a2, l2 = stretch(P, 0, 0.1); m = max(1, round(l2 / 0.85)); tube_rail(A, P, 0.200, [l2 * k / m for k in range(1, m)], a2, g, Q, r=0.0175, br=0.10, flange=0.032)

def cleat_at(A, x, sg, l=0.22, d=0.052):
    """a horn cleat on the cap, lying the way the cap goes, on its pad"""
    p = cap_at(x, sg, d); q = cap_at(x + 0.03, sg, d) - cap_at(max(0.0, x - 0.03), sg, d); t = q.normalized()
    if Q == 2: obb(A, p + V((0, 0, 0.003)), t * (l * 0.33), V((-t.y, t.x, 0)) * 0.026, (0, 0, 0.004), C['galv'], 0.002); F.cleat(A, p + V((0, 0, 0.006)), (0, 0, 1), t, l, C['galv'])
    elif Q: obox(A, p + V((0, 0, 0.02)), t * (l / 2), V((-t.y, t.x, 0)) * 0.013, (0, 0, 0.012), C['galv'])

def sheathing(A, X, sg, down, m, inner=0.085):
    """aluminium plate over the cap, down its outside and a hand down the inside, where the gear comes over it"""
    um = [0.004, 0.012, 0.030] + [0.030 + (down - 0.030) * k / 3 for k in (1, 2, 3)]; e = 0.0030; R = []
    for x in X:
        r = [inn(x, u - e * (u < 0.01), d, sg) for u, d in ((0.100, WT_ + 0.0045), (0.040, 0.0745), (0.022, 0.0845), (0.008, 0.0845), (0.0, 0.070), (0.0, 0.040))]
        for u in um:
            o = -0.012 * ss(0.022, 0.004, u) - 0.012 * ss(0.012, 0.0, u); r.append(topside(x, cap(x, sg) - u, 1, o + e)[0])
        R.append([A.v((p.x, sg * p.y, p.z)) for p in r])
    k = len(R[0]); W_ = [(-1, 0.1), (-1, -0.4), (-1, 0.1), (-0.6, 1), (0, 1), (0.4, 1), (0.8, 0.8), (1, 0.3)]
    for i in range(len(R) - 1):
        n = nrm((X[i] + X[i + 1]) / 2, 2.2)
        for j in range(k - 1): w_ = W_[j] if j < len(W_) else (1, 0.17); A.f([R[i][j], R[i + 1][j], R[i + 1][j + 1], R[i][j + 1]], m, (n[0] * w_[0], sg * n[1] * w_[0], w_[1]))
    if Q == 2:
        for i in range(1, len(X), 2): p, n = topside(X[i], cap(X[i], sg) - down + 0.022, sg, e + 0.0005); lathe(A, p, n, [(0, 0.006), (0.002, 0.0045)], C['galv'], 7)

def hold_hatch(A):
    """the hold's hatch: a moulded coaming with a rounded foot, over it the white moulded lid, its sides drawn in and its corners soft, the tread worn on
    top, two flush rings to lift it by, dogs along its sides"""
    x0, x1, y0, y1 = HOLD; zd = z_deck(HC) + 0.02; zt = z_deck(HC) + HATCH_H; hi = Q == 2; w = C['white']; ck = C['deck']
    if not hi: abox(A, x0, x1, y0, y1, zd - 0.05, zt, w if Q else ck); Q and A.poly([(x0, y0, zt + 0.002), (x1, y0, zt + 0.002), (x1, y1, zt + 0.002), (x0, y1, zt + 0.002)], ck, (0, 0, 1)); return
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; lx, ly = x1 - x0, y1 - y0; up = V((0, 0, 1)); s = C['steel']
    R = lambda g, r, z, fol=0.0: [(x, y, z + (ddeck(x, y) - zd if fol else 0.0)) for x, y in rrect(cx, cy, lx + 2 * g, ly + 2 * g, r, 6)]
    F.loft(A, [R(0.055, 0.12, zd - 0.004, 1), R(0.034, 0.11, zd + 0.006, 1), R(0.014, 0.10, zd + 0.024, 1), R(0.004, 0.095, zd + 0.055, 1), R(-0.012, 0.09, zd + 0.150)], lambda i: w, cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.2)))
    crn = lambda g: [(x, y, zt - 0.014 + 0.014 * (1 - (abs(y) / (ly / 2)) ** 2)) for x, y in rrect(cx, cy, lx + 2 * g, ly + 2 * g, max(0.02, 0.09 + g), 6)]
    F.loft(A, [R(-0.006, 0.085, zt - 0.152), R(0.010, 0.090, zt - 0.150), R(0.012, 0.090, zt - 0.140), R(-0.004, 0.090, zt - 0.040), R(-0.012, 0.090, zt - 0.024), crn(-0.034), crn(-0.050)], lambda i: w, cap0=True, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.25 if mid.z > zt - 0.13 else -0.3 if mid.z < zt - 0.145 else 0.1)))
    I = crn(-0.050); m_ = [(cx + (x - cx) * k_, y, z) for x, y, z in I for k_ in (1,)]; J = [(x, y * 0.5, zt - 0.014 + 0.014 * (1 - (abs(y * 0.5) / (ly / 2)) ** 2)) for x, y, _ in I]; F.loft(A, [I, J], lambda i: ck, cap0=False, cap1=True, out=lambda mid, cc: up)
    F.tread_plate(A, x0 + 0.09, x1 - 0.09, y0 + 0.09, y1 - 0.09, zt - 0.006, ck, inside=lambda x, y: abs(y) > 0.30 and all(math.hypot(x - a, y - b) > 0.09 for a, b in ((x1 - 0.17, -0.42), (x1 - 0.17, 0.42))), pitch=0.085, L=0.042, w=0.010, h=0.0024, soft=True); F.tread_plate(A, x0 + 0.09, x1 - 0.09, -0.30, 0.30, zt - 0.0012, ck, pitch=0.085, L=0.042, w=0.010, h=0.0024, soft=True)
    for y in (-0.42, 0.42):                                                                       # the lifting rings in their cups
        c = V((x1 - 0.17, y, zt - 0.0045)); lathe(A, c, up, [(0.0015, 0.055), (0.0045, 0.053), (0.003, 0.045), (-0.004, 0.042), (-0.005, 0.004)], s, 20, caps=False); F.atorus(A, c + V((0, 0, 0.004)), (0, 0.10, 1), 0.030, 0.0045, lambda a: s, seg=20, rseg=6)
    for sg in (1, -1):
        for x in (x0 + 0.30, x1 - 0.30):                                                           # the dogs: a hinged clamp from the coaming up over the lid's edge
            c = V((x, sg * (y1 + 0.006), zd + 0.110)); o = V((0, sg, 0)); obb(A, c, (0.024, 0, 0), o * 0.007, up * 0.030, s, 0.003); sweep(A, bend([c + o * 0.012 - up * 0.02, c + o * 0.030, c + o * 0.026 + up * 0.058, c - o * 0.018 + up * 0.062], 0.014, 3), 0.0068, s, 8); lathe(A, c + o * 0.012 - V((0.026, 0, 0.02)), (1, 0, 0), [(0, 0.007), (0.052, 0.007)], s, 8)
    sweep(A, [V(p) for p in R(-0.013, 0.086, zt - 0.158)], 0.007, C['rubber'], 6, closed=True)

def corrugated(A, c, u, L_, h, n, m, t=0.020, k=4):
    """a pound board of corrugated aluminium: L_ long along u from its middle c, h high, facing n: its folds along it, a flat edge at the ends"""
    c, u, n = V(c), V(u).normalized(), V(n).normalized(); up = V((0, 0, 1)); pr = [(-h / 2, 0.0), (-h / 2 + 0.012, 0.0)]; q = (h - 0.024) / k
    for i in range(k): a = -h / 2 + 0.012 + i * q; pr += [(a + q * 0.18, t), (a + q * 0.60, t), (a + q * 0.78, 0.0), (a + q, 0.0)]
    pr.append((h / 2, 0.0))
    for f, sd in ((1, 0.0), (-1, -0.0025)):
        rows = [[A.v(c + u * (e * L_ / 2) + up * b + n * (a + sd)) for b, a in pr] for e in (-1, 1)]
        for i in range(len(pr) - 1): db, da = pr[i + 1][0] - pr[i][0], pr[i + 1][1] - pr[i][1]; A.f([rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]], m, (n * db - up * da) * f)
    for e in (-1, 1): obb(A, c + u * (e * (L_ / 2 + 0.002)) + n * (t / 2), u * 0.004, n * (t / 2 + 0.003), up * (h / 2), m, 0.001)

# the gear tower to port aft: a room for the gear's machinery, drawn in to its top, with the arm from it in over the deck that the net roller hangs from
# (not modelled: it is bought) and the mizzen on the arm's root
TWR = (1.32, 2.46, 0.98)                                        # its foot: x from, to, its inner side; the outer side follows the bulwark
TWT = (1.52, 2.32, 1.10, 1.62); Z_TW = WLE + 2.80               # its top: x from, to, y from, to; how high
MIZ = (2.05, 0.90)                                              # the mizzen's foot
ARM = (2.72, 0.30)                                              # the arm's end over the deck
def twr_ring(t, g=0.0):
    """the tower's outline at t (0 its foot, 1 its top), g out from it"""
    yo = lambda x: ybw(x) - 0.012; a = lambda i, j: lerp(TWR[i], TWT[j], t); x0, x1 = a(0, 0) - g, a(1, 1) + g; y0 = lerp(TWR[2], TWT[2], t) - g; P = [(x0, y0), (x1, y0), (x1, lerp(yo(TWR[1]), TWT[3], t) + g), (x0, lerp(yo(TWR[0]), TWT[3], t) + g)]
    return round_plan(P, [0.07 + g] * 4, {2:4, 1:1, 0:0}[Q]) if Q else P
def tower(A):
    hi = Q == 2; w = C['white']; up = V((0, 0, 1)); z0 = z_deck(1.9); s, g = C['steel'], C['galv']
    Z = lambda P, t, dz=0.0: [(x, y, (ddeck(x, y) if t == 0 else lerp(z0, Z_TW, t)) + dz) for x, y in P]
    T = [0.0, 0.03, 0.25, 0.5, 0.75, 0.97, 1.0] if hi else [0.0, 1.0]; rings = [Z(twr_ring(t, (0.030 if t == 0 else 0.004 if t == 0.03 else -0.012 if t == 1.0 and hi else 0.0)), t, -0.004 if t == 0 else 0.0) for t in T]
    F.loft(A, rings, lambda i: w, cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.15)))
    # the arm: a box of plate from the tower's top forward and in over the deck, its underside rising to its end; the mizzen's seat on it
    a = V((1.98, 1.30, Z_TW - 0.02)); b = V((ARM[0], ARM[1], Z_TW - 0.015)); d = (b - a); d.z = 0; l = d.length; d = d.normalized(); e = V((-d.y, d.x, 0)); hw = 0.115; pr = [(0.0, -0.36), (l * 0.42, -0.19), (l, -0.115), (l, 0.0), (0.0, 0.0)]
    for sg in (1, -1): A.poly([a + d * p + up * q + e * (sg * hw) for p, q in pr], w, e * sg)
    for (p, q), (p1, q1) in zip(pr, pr[1:] + pr[:1]):
        if (p, p1) == (0.0, 0.0): continue
        n = d * (q1 - q) * 1.0 - up * (p1 - p); A.poly([a + d * p + up * q + e * hw, a + d * p1 + up * q1 + e * hw, a + d * p1 + up * q1 - e * hw, a + d * p + up * q - e * hw], w, n)
    if not hi: return
    for sg in (1, -1): sweep(A, [a + d * 0.10 + e * (sg * hw), b + e * (sg * hw)], 0.0075, w, 6)                                                 # its welded edges
    k = b - up * 0.115 - d * 0.10; obb(A, k - up * 0.045, d * 0.035, e * 0.006, up * 0.060, g, 0.003); F.atorus(A, k - up * 0.070, e, 0.020, 0.007, lambda t: g, seg=16, rseg=6)          # the eye under its end that the net roller is hung in
    for i in range(6): t = 0.16 + 0.12 * i; obb(A, a + d * (l * t) + up * 0.004 + e * 0.05, d * 0.004, e * 0.05, up * 0.004, g, 0.001)
    # its little door inboard: a frame, the dark inside, the leaf hooked open against the wall abaft it; the square light over the deck
    xi = lambda t: lerp(TWR[2], TWT[2], t); on = lambda x, z, o=0.0: V((x, xi((z - z0) / (Z_TW - z0)) - o, z)); n = V((0, -1, 0)); xa, xb = 1.94, 2.24; za, zb = WLE + 1.52, WLE + 1.98
    A.poly([on(x, z, 0.0012) for x, z in ((xa, za), (xb, za), (xb, zb), (xa, zb))], C['cabin'], n)
    for p, q in (((xa, za), (xb, za)), ((xb, za), (xb, zb)), ((xb, zb), (xa, zb)), ((xa, zb), (xa, za))): c = (on(*p, 0.004) + on(*q, 0.004)) / 2; v = (on(*q) - on(*p)); obb(A, c, v / 2 + v.normalized() * 0.014, n * 0.005, v.normalized().cross(n) * 0.014, C['alu'], 0.002)
    c = on(xa - 0.185, (za + zb) / 2, 0.022); v = (on(xa, zb) - on(xa, za)).normalized(); obb(A, c, (0.155, 0, 0), n * 0.008, v * 0.235, w, 0.004); lathe(A, c + V((-0.11, -0.008, 0)), n, [(0, 0.022), (0.010, 0.020), (0.012, 0.008)], s, 12); obb(A, c + V((-0.095, -0.022, 0)), (0.040, 0, 0), n * 0.004, (0, 0, 0.007), s, 0.002)
    for z in (za + 0.09, zb - 0.09): lathe(A, on(xa - 0.016, z - 0.03, 0.012), v, [(0, 0.007), (0.06, 0.007)], s, 8)
    # rungs up its fore face to the winch and the mizzen; the hydraulic pipes up its inner corner in their clamps and out along the arm
    f = lambda t, y, o=0.0: V((lerp(TWR[1], TWT[1], t) + o, y, lerp(z0, Z_TW, t)))
    for t in (0.20, 0.33, 0.46, 0.59, 0.72, 0.85): p = f(t, 1.30); sweep(A, bend([p + V((0, -0.13, 0)), p + V((0.075, -0.13, 0.02)), p + V((0.075, 0.13, 0.02)), p + V((0, 0.13, 0))], 0.03, 4), 0.0095, g, 8)
    for i in range(3):
        o = 0.030 + 0.026 * i; q = [on(1.62 + o, z0 + 0.10, 0.018), on(1.70 + o, Z_TW - 0.42, 0.018), on(1.76 + o, Z_TW - 0.20 + 0.02 * i, 0.030), a + d * (l * 0.55) - e * (hw + 0.016) + up * (-0.050 - 0.026 * i), b - d * 0.12 - e * (hw + 0.016) + up * (-0.035 - 0.026 * i)]; sweep(A, bend(q, 0.06, 4), 0.0092, g if i < 2 else C['black'], 8)
        k_ = b - d * 0.12 - e * (hw + 0.016) + up * (-0.035 - 0.026 * i); lathe(A, k_, d, [(-0.004, 0.012), (0.012, 0.0145), (0.030, 0.0145), (0.034, 0.010)], C['brass'], 10)                                  # and end in their couplings, capped
    for t in (0.30, 0.62): z = lerp(z0, Z_TW, t); obb(A, on(1.70 + 0.05 * t + 0.02, z, 0.020), (0.055, 0, 0), n * 0.012, up * 0.012, C['frame'], 0.002)
    for x in (1.45, 2.36): lathe(A, V((x, twr_ring(0.0)[0][1], 0)) * 0 + dkp(x, TWR[2] - 0.055), up, [(-0.004, 0.016), (0.004, 0.015), (0.010, 0.008)], g, 8)

def bulwark_inside(A):
    """inside the bulwark: aluminium frames every sixty centimetres from the deck to under the cap, two wooden battens along them"""
    if Q < 2: return
    for sg in (1, -1):
        X = [x for x in [0.42 + 0.60 * k for k in range(9)] if x < 5.5 and not (sg > 0 and TWR[0] - 0.12 < x < TWR[1] + 0.12) and all(abs(x - q) > SLOT[0] / 2 + 0.035 for q in SLOTS)]
        X += [q + e for q in SLOTS for e in (-0.225, 0.225) if q + e > 0.6 and not (sg > 0 and TWR[0] - 0.12 < q + e < TWR[1] + 0.12)] if False else []; I = lambda x, u, o=0.0: (lambda p: V((p.x, sg * p.y, p.z)))(inn(x, u, WT_ + 0.002 + o, sg))
        for x in X:
            f = cap(x, sg) - z_deck(x); P = [I(x, u) for u in (0.05, f * 0.5, f - 0.055)]; Pi = [I(x, u, 0.034) for u in (0.05, f * 0.5, f - 0.055)]; t = (I(x + 0.05, 0.3) - I(x - 0.05, 0.3)).normalized()
            for i in range(2):
                a, b, c, d = P[i], P[i + 1], Pi[i + 1], Pi[i]; n = (d - a).normalized()
                for e in (1, -1): A.poly([a + t * (0.022 * e), b + t * (0.022 * e), c + t * (0.022 * e), d + t * (0.022 * e)], C['alu'], t * e)
                A.poly([d + t * 0.022, c + t * 0.022, c - t * 0.022, d - t * 0.022], C['alu'], n)
            A.poly([P[0] + t * 0.022, P[0] - t * 0.022, Pi[0] - t * 0.022, Pi[0] + t * 0.022], C['alu'], (0, 0, 1))
        for a, b in ([(0.30, TWR[0] - 0.05), (TWR[1] + 0.05, 5.46)] if sg > 0 else [(0.42, 3.62), (3.98, 5.46)]):
            n = max(3, round((b - a) / 0.16)); hh = min(cap(x_, sg) - z_deck(x_) for x_ in (a, b))
            for u, h_ in ((0.105, 0.045),) if (sg < 0 and a > 3.7) else ((0.120, 0.055), (0.225, 0.055)):
                R = [[A.v(I(lerp(a, b, k / n), u + du, o)) for du, o in ((-h_ / 2, 0.036), (-h_ / 2, 0.052), (-h_ / 2 + 0.006, 0.056), (h_ / 2 - 0.006, 0.056), (h_ / 2, 0.052), (h_ / 2, 0.036))] for k in range(n + 1)]
                for r0, r1 in zip(R, R[1:]):
                    for j, o in enumerate(((0, 0, 1), (0, -sg, 0.6), (0, -sg, 0), (0, -sg, -0.6), (0, 0, -1))): A.f([r0[j], r1[j], r1[j + 1], r0[j + 1]], C['plank'], o)
                    A.f([r0[0], r1[0], r1[5], r0[5]], C['plank'], (0, sg, 0))
                for r, e in ((R[0], -1), (R[-1], 1)): A.f(r, C['plank'], (e, 0, 0))

def waist(A):
    """where the line and the nets are hauled to starboard: aluminium plate over the cut-down cap, a shield of plate abaft it, a rubbing bar outside"""
    m = C['alu']; hi = Q == 2
    if not Q: return
    x0, x1 = WAIST[1], WAIST[2]
    if hi: sheathing(A, [x0 + 0.01 + (x1 - x0 - 0.02) * k / 12 for k in range(13)], -1, 0.115, m)
    x, h, l = WAIST[0] - 0.02, 0.27, 0.30; p = cap_at(x, -1, 0.046); q = cap_at(x - l, -1, 0.046); t = q - p; t.z = 0; t = t.normalized(); n = V((t.y, -t.x, 0)); n = n if n.y < 0 else -n      # the shield: a plate standing on the cap, its top corners round
    z0 = lambda u: cap(x - u, -1) + 0.002; r = 0.07; P = [V((p.x, p.y, 0)) + t * u + V((0, 0, z0(u) + v)) for u, v in [(0.0, 0.0)] + [(r - r * math.cos(a), h - r + r * math.sin(a)) for a in (0.0, 0.52, 1.05, 1.571)] + [(l - r + r * math.sin(a), h * 0.84 - r + r * math.cos(a)) for a in (0.0, 0.52, 1.05, 1.571)] + [(l, 0.0)]]
    for s_ in (1, -1): A.poly([v + n * (0.004 * s_) for v in P], m, n * s_)
    for i in range(len(P)): u, v = P[i], P[(i + 1) % len(P)]; A.poly([u + n * 0.004, v + n * 0.004, v - n * 0.004, u - n * 0.004], m, (u + v) / 2 - sum(P, V()) / len(P))
    if hi:
        rbar = [v - n * 0.004 for v in P[1:-1]]; sweep(A, [P[0] + V((0, 0, 0.01))] + rbar + [P[-1] + V((0, 0, 0.01))], 0.011, m, 6)                     # a bar welded round its edge
        for k in (0.14, 0.86): c = p + t * (l * k); c = V((c.x, c.y, z0(l * k))); obb(A, c - n * 0.020, t * 0.024, n * 0.022, (0, 0, 0.0035), m, 0.001); lathe(A, c - n * 0.026 + V((0, 0, 0.003)), (0, 0, 1), [(0, 0.008), (0.006, 0.007)], C['galv'], 6)

def capstan(A):
    """the old hydraulic capstan before the after wall: the rusty foot bolted to the deck, the pipe up, the three grooved hauling discs, the head; its hoses"""
    x, y = CAPSTAN; zd = ddeck(x, y); m = C['iron']; up = V((0, 0, 1)); hi = Q == 2
    if not hi: Q and lathe(A, (x, y, zd - 0.01), up, [(0, 0.11), (0.30, 0.07), (0.40, 0.13), (0.62, 0.10)], m, 8); return
    lathe(A, (x, y, zd - 0.003), up, [(0, 0.150), (0.014, 0.150), (0.016, 0.105), (0.030, 0.085), (0.110, 0.080), (0.125, 0.092), (0.150, 0.092), (0.165, 0.078), (0.300, 0.072), (0.330, 0.090), (0.350, 0.090)], m, 28)
    for k in range(8): a = math.pi * k / 4 + 0.2; lathe(A, (x + 0.128 * math.cos(a), y + 0.128 * math.sin(a), zd + 0.011), up, [(0, 0.012), (0.010, 0.012), (0.012, 0.007), (0.018, 0.006)], m, 6)
    lathe(A, (x, y, zd + 0.347), up, [(0, 0.06), (0.004, 0.118), (0.014, 0.122), (0.026, 0.092), (0.040, 0.090), (0.052, 0.126), (0.064, 0.126), (0.076, 0.082), (0.094, 0.080), (0.106, 0.114), (0.118, 0.114), (0.130, 0.064), (0.190, 0.054), (0.215, 0.070), (0.232, 0.074), (0.240, 0.060), (0.242, 0.020), (0.252, 0.016), (0.254, 0.002)], m, 28)
    for sg in (1, -1): p = V((x + 0.085, y + 0.030 * sg, zd + 0.06)); lathe(A, p - V((0.02, 0, 0)), (1, 0, 0), [(0, 0.016), (0.032, 0.016), (0.034, 0.011)], C['brass'], 8); sweep(A, bend([p, p + V((0.10, 0, 0.0)), V((x + 0.20, y + 0.03 * sg - 0.03, zd + 0.02)), V((WX0 + 0.01, y + 0.04 * sg - 0.10, zd + 0.075))], 0.05, 5), 0.0115, C['hose'], 8); lathe(A, V((WX0, y + 0.04 * sg - 0.10, zd + 0.075)), (-1, 0, 0), [(0, 0.024), (0.006, 0.022), (0.012, 0.014)], s_ := C['steel'], 12)

def exhaust(A):
    """the engine's exhaust: out of a moulded box on the deck, lagged up along the after wall to over a man's head, then the bare pipe past the roof's edge, bent
    aft and cut aslant, sooty; its stays to the wall"""
    x, y = EXH; zd = ddeck(x, y); up = V((0, 0, 1)); hi = Q == 2; m = C['iron']; _, _, _, zr_ = wh_z(); zt = zr_ + 0.33; r = 0.052
    P = [V((x, y, zd)), V((x, y, zt - 0.04)), V((x - 0.32, y, zt + 0.24))]
    if not hi: sweep(A, P, 0.055 if not Q else 0.060, m, 6 if Q else 3); return P[-1]
    F.loft(A, [[(a, b, (ddeck(a, b) if k < 1 else 0) + z) for a, b in rr(x + 0.02, y, w_, w_ + 0.02, 0.05, 4)] for k, (z, w_) in enumerate(((-0.004, 0.300), (zd + 0.015, 0.270), (zd + 0.20, 0.245), (zd + 0.215, 0.225)))], lambda i: C['white'], cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.2)))
    lathe(A, (x, y, zd + 0.212), up, [(0, 0.085), (0.010, 0.084), (0.014, 0.060)], m, 20)
    # the lagging: glass cloth in turns under its wire, a little uneven
    n = 10; z0, z1 = zd + 0.235, zd + 1.36; lathe(A, (x, y, z0), up, [(0, 0.055)] + [q for k in range(n) for q in ((lerp(0, z1 - z0, (k + 0.06) / n), 0.0885 + 0.004 * hsh(k)), (lerp(0, z1 - z0, (k + 0.90) / n), 0.0905 + 0.004 * hsh(k + 3)))] + [(z1 - z0, 0.054)], C['lag'], 20)
    for k in range(1, n, 2): lathe(A, (x, y, lerp(z0, z1, k / n)), up, [(-0.003, 0.0900), (0.0, 0.0955), (0.003, 0.0900)], C['galv'], 20, caps=False)
    B = bend([V((x, y, z1 - 0.02)), P[1], P[2]], 0.20, 8); sweep(A, B, r, m, 20, caps=False); d = (P[2] - P[1]).normalized()
    lathe(A, P[2] - d * 0.030, d, [(0, r + 0.002), (0.004, r + 0.006), (0.026, r + 0.006), (0.030, r + 0.002), (0.030, r - 0.006), (-0.06, r - 0.008)], m, 20, caps=False); lathe(A, P[2] - d * 0.085, d, [(0, r - 0.007), (0.0005, 0.0005)], C['black'], 18, caps=False)
    for z in (zd + 0.80, zd + 1.42, zr_ - 0.10): R_ = 0.096 if z < z1 else r + 0.001; lathe(A, (x, y, z), up, [(-0.012, R_), (-0.011, R_ + 0.005), (0.011, R_ + 0.005), (0.012, R_)], C['steel'], 20, caps=False); obb(A, V(((x + R_ + WX0) / 2, y, z)), ((WX0 - x - R_) / 2 + 0.002, 0, 0), (0, 0.004, 0), (0, 0, 0.012), C['steel'], 0.001); obb(A, V((WX0 - 0.003, y, z)), (0.003, 0, 0), (0, 0.030, 0), (0, 0, 0.030), C['steel'], 0.001)
    return P[-1]

def stern_gear(A):
    """the flagstaff with the stern light, the ladder over the stern (FOR-2013-11-22-1404 § 63: its lowest rung at least 30 cm under the water, with
    hand holds), the quarters' cleats"""
    hi = Q == 2; s = C['alu']; up = V((0, 0, 1)); f = cap_at(POLE, 1, 0.052); h = V((f.x - 0.085, f.y, f.z + 1.17)); globals()['POLE_F'] = f
    sweep(A, [f, h], 0.0125, C['steel'], 10 if hi else 3)
    if Q: F.stern_lantern(A, V((h.x, h.y, f.z + 1.212)), (-1, 0, 0), C['lampW'], C['frame'])
    if hi: ax = (h - f).normalized(); st_ = C['steel']; foot(A, f, 0.040, st_); lathe(A, f, ax, [(0.004, 0.022), (0.11, 0.021), (0.114, 0.013)], st_, 14); lathe(A, f + ax * 0.08 + V((0, 0.021, 0)), (0, 1, 0), [(0, 0.008), (0.014, 0.008)], C['chrome'], 8); lathe(A, h - ax * 0.10 + V((0.0, 0.013, 0)), (0, 1, 0), [(0, 0.004), (0.022, 0.004), (0.026, 0.010)], st_, 8)
    if not Q: return
    zc = cap(0.0); W = LAD_W; za, zb = zc + 0.30, WLE - 0.42; X = lambda y, z: stern_x(abs(y), z) if z <= zs(0.0) else top0(stern_x(abs(y), zs(0.0)), z - zs(0.0)).x; pt = lambda y, z: V((X(y, z), y, z))
    q0 = [pt(y, zs(0.0) - 0.05) for y in (LAD - W, LAD + W)]; al = (q0[1] - q0[0]); al.z = 0; al = al.normalized(); n = V((-al.y, al.x, 0)); n = n if n.x < 0 else -n; mid = (q0[0] + q0[1]) / 2
    off_ = max((pt(y, z) - mid).dot(n) for y in (LAD - W, LAD, LAD + W) for z in (zc - 0.02, zs(0.0), zs(0.0) - 0.3, 1.8)) + 0.020 + 0.046; st = []
    for e in (-1, 1):
        a = mid + al * (W * e); o = a + n * off_; ci = min((cap_at(x, 1, 0.050) for x in [0.0005 * k ** 2 for k in range(26)]), key=lambda p: abs((p - a).dot(al))); T = [V((ci.x, ci.y, zc + 0.004)), V((ci.x, ci.y, za - 0.10)), V((lerp(ci.x, o.x, 0.5), lerp(ci.y, o.y, 0.5), za)), V((o.x, o.y, za - 0.10)), V((o.x, o.y, zc - 0.10)), V((o.x, o.y, zb))]
        P_ = bend(T, 0.055, 6) if hi else T; st.append(T[3]); sweep(A, P_, 0.0175, s, 10 if hi else 3)
        if hi:
            foot(A, T[0], 0.034, s); lathe(A, T[5], (0, 0, -1), [(0, 0.0175), (0.012, 0.0175), (0.020, 0.010)], C['rubber'], 10)
            for z in (zs(0.0) - 0.14, WL + 0.20): p = pt(a.y, z); w_ = V((o.x, o.y, z)); sweep(A, [p, w_], 0.010, s, 8); lathe(A, p, n, [(-0.003, 0.024), (0.006, 0.022), (0.010, 0.012)], s, 12)
    for r in (-0.36, -0.08, 0.20, 0.48, 0.76, 1.04, 1.32):
        z = WLE + r; a, b = [V((p.x, p.y, z)) for p in st]; sweep(A, [a, b], 0.0125, s, 8 if hi else 3)
        if hi and r < 1.2: obb(A, (a + b) / 2 + up * 0.012, (b - a) * 0.42, n * 0.022, up * 0.005, C['check'], 0.002)
    for sg, x, l in ((1, 0.46, 0.24), (-1, 0.40, 0.24), (1, 5.02, 0.22), (-1, 3.52, 0.22)): cleat_at(A, x, sg, l)

def anchor_gear(A):
    """on the foredeck: the electric winch, the chain to the low plate roller over the stem, the bitts, the hatch down to the cabin, the vents, a coil of
    mooring rope and the green line made fast round the rail"""
    hi = Q == 2; s = C['steel']; up = V((0, 0, 1)); g = C['galv']; zw = rdeck(WIND, 0)
    if Q == 0: return
    zr_ = cap(XF - 0.02) + 0.020; xe = XF - 0.075
    if not hi:
        abox(A, WIND - 0.14, WIND + 0.14, -0.20, 0.20, zw - 0.01, zw + 0.20, g); obox(A, (10.36, 0, zr_ + 0.01), (0.36, 0, 0), (0, 0.06, 0), (0, 0, 0.05), C['alu']); x0, x1, y0, y1 = HATCH_F; abox(A, x0, x1, y0, y1, rdeck(8.5, 0) - 0.02, rdeck(8.5, 0) + 0.075, C['white'])
        for y in (0.0,): sweep(A, [(7.98 + 1.45, 0.30, rdeck(9.4, 0.3)), (9.43, 0.30, rdeck(9.4, 0.3) + 0.2)], 0.035, g, 5); sweep(A, [(9.43, -0.30, rdeck(9.4, 0.3)), (9.43, -0.30, rdeck(9.4, 0.3) + 0.2)], 0.035, g, 5)
        for x in (6.30, 6.46): sweep(A, [(x, -1.31, rdeck(x, 1.31)), (x, -1.31, WLE + 2.60)], 0.052, C['white'], 5)
        return
    c = V((WIND, 0, zw)); rbox(A, WIND - 0.17, WIND + 0.15, -0.115, 0.115, zw - 0.02, zw + 0.026, g, 0.010); rbox(A, WIND - 0.095, WIND + 0.095, -0.080, 0.080, zw + 0.02, zw + 0.215, g, 0.026); rbox(A, WIND - 0.085, WIND + 0.085, -0.070, 0.070, zw + 0.213, zw + 0.226, g, 0.006)
    lathe(A, c + V((-0.10, 0, 0.115)), (-1, 0, 0), [(0, 0.062), (0.010, 0.062), (0.012, 0.055), (0.135, 0.055), (0.150, 0.044), (0.154, 0.010)], C['black'], 20)
    lathe(A, c + V((0, 0.075, 0.135)), (0, 1, 0), [(0, 0.040), (0.022, 0.040), (0.026, 0.078), (0.040, 0.078), (0.052, 0.047), (0.090, 0.042), (0.118, 0.066), (0.130, 0.067), (0.134, 0.030)], s, 22)
    lathe(A, c + V((0, -0.075, 0.135)), (0, -1, 0), [(0, 0.040), (0.018, 0.040), (0.022, 0.086), (0.036, 0.086), (0.046, 0.058), (0.062, 0.058), (0.072, 0.086), (0.086, 0.086), (0.092, 0.030), (0.108, 0.026)], s, 22)
    for k in range(5): a = 2 * math.pi * k / 5; obb(A, c + V((0.062 * math.cos(a), -0.129, 0.135 + 0.062 * math.sin(a))), V((-math.sin(a), 0, math.cos(a))) * 0.010, (0, 0.010, 0), V((math.cos(a), 0, math.sin(a))) * 0.006, s, 0.002)
    lathe(A, c + V((-0.06, 0.092, 0.03)), up, [(0, 0.012), (0.05, 0.012)], s, 8); sweep(A, bend([c + V((-0.06, 0.092, 0.075)), c + V((-0.10, 0.092, 0.135)), c + V((-0.19, 0.092, 0.20))], 0.03, 4), 0.008, s, 8)           # the brake's lever
    # the roller: two rounded cheeks of plate lying low along the deck and out over the stem, as on every photograph
    dz = lambda x: cap(min(x, XF)) + 0.004 + fcamb(0, max(1e-3, fore(min(x, XF - 0.02), FE[1][1]).y)); poly = [(9.92, dz(9.92) - 0.004), (10.30, dz(10.30) - 0.004), (XF - 0.06, zr_ - 0.030), (XF + 0.01, zr_ - 0.075)] + [(XF + RLX + 0.080 * math.sin(t), zr_ + 0.005 - 0.080 * math.cos(t)) for t in [math.pi * k / 7 for k in range(8)]] + [(10.10, dz(10.1) + 0.075), (9.95, dz(9.95) + 0.045)]
    for sg in (1, -1): F.prism_side(A, poly, sg * 0.062, sg * 0.070, C['alu'])
    for x, z in ((XF + RLX, zr_ + 0.005),): lathe(A, (x, -0.060, z), (0, 1, 0), [(0, 0.052), (0.020, 0.040), (0.060, 0.034), (0.100, 0.040), (0.120, 0.052)], C['rubber'], 20); lathe(A, (x, -0.080, z), (0, 1, 0), [(0, 0.014), (0.006, 0.016), (0.154, 0.016), (0.160, 0.014)], g, 10)
    lathe(A, (XF + RLX - 0.035, -0.076, zr_ + 0.071), (0, 1, 0), [(0, 0.007), (0.152, 0.007)], g, 8); lathe(A, (10.16, -0.076, dz(10.16) + 0.040), (0, 1, 0), [(0, 0.009), (0.152, 0.009)], g, 8)
    chain(A, [c + V((0.03, -0.129, 0.205)), V((WIND + 0.20, -0.070, zw + 0.175)), V((9.95, -0.004, dz(9.95) + 0.085)), V((XF + RLX - 0.04, 0, zr_ + 0.052))], g, pitch=0.043, sag=0.012, seg=5); lathe(A, (WIND - 0.02, -0.135, zw), up, [(-0.002, 0.052), (0.008, 0.050), (0.030, 0.038), (0.034, 0.030), (0.012, 0.026)], g, 16, caps=False); sweep(A, [c + V((-0.022, -0.133, 0.075)), (WIND - 0.022, -0.134, zw + 0.012)], 0.010, g, 7)
    # the bitts: two posts with a cross bar, a horn out on each side
    xb = 9.43; b = [V((xb, y, rdeck(xb, 0.30) - 0.004)) for y in (0.30, -0.30)]
    for q in b: lathe(A, q, up, [(0, 0.070), (0.010, 0.068), (0.012, 0.038), (0.225, 0.037), (0.235, 0.046), (0.250, 0.046), (0.256, 0.030)], g, 18)
    # the cabin's hatch: moulded coaming, a tinted pane in an aluminium frame, hinges aft
    x0, x1, y0, y1 = HATCH_F; cx, cy = (x0 + x1) / 2, 0; zh_ = rdeck(cx, 0) + 0.085; R = lambda g_, r, z, fo=0: [(x, y, z if not fo else rdeck(x, y) + z) for x, y in rrect(cx, cy, x1 - x0 + 2 * g_, y1 - y0 + 2 * g_, r, 5)]
    F.loft(A, [R(0.040, 0.10, -0.003, 1), R(0.018, 0.085, 0.010, 1), R(0.006, 0.075, 0.035, 1), R(0.0, 0.07, zh_ - 0.022)], lambda i: C['white'], cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.2)))
    F.loft(A, [R(0.008, 0.075, zh_ - 0.021), R(0.012, 0.075, zh_ - 0.017), R(0.012, 0.075, zh_ - 0.004), R(0.007, 0.070, zh_), R(-0.026, 0.045, zh_)], lambda i: C['alu'], cap0=True, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, (mid.z - zh_ + 0.012) * 10))); F.loft(A, [R(-0.026, 0.045, zh_), R(-0.029, 0.042, zh_ - 0.003)], lambda i: C['alu'], cap0=False, cap1=False, out=lambda mid, cc: V((cc.x - mid.x, cc.y - mid.y, 0.2))); A.poly(R(-0.029, 0.042, zh_ - 0.003), C['screen'], up)
    for y in (-0.17, 0.17): obb(A, (x0 - 0.020, y, zh_ - 0.012), (0.024, 0, 0), (0, 0.028, 0), (0, 0, 0.007), C['alu'], 0.003); lathe(A, (x1 - 0.055, y, zh_ - 0.003), up, [(0, 0.015), (0.006, 0.014), (0.008, 0.006)], C['black'], 12)
    F.mushroom_vent(A, (7.94 + 0.12, 0.62, rdeck(8.06, 0.62) - 0.003), s, r=0.050, h=0.080)
    # the two white swan-necked vents to the engine's room against the house to starboard, on their bolted flange
    for x in (6.30, 6.46):
        z = rdeck(x, 1.31); y = -1.31; P = [V((x, y, z)), V((x, y, WLE + 2.52))] + [V((x - 0.085 + 0.085 * math.cos(t), y, WLE + 2.52 + 0.085 * math.sin(t))) for t in [math.pi * k / 9 for k in range(1, 10)]] + [V((x - 0.17, y, WLE + 2.40))]
        if x > 6.4: P = [V((2 * 6.38 - p.x, p.y, p.z)) for p in [V((2 * 6.38 - q.x, q.y, q.z)) for q in P]]; P = [V((x + (x - p.x), p.y, p.z)) for p in P]
        sweep(A, P, 0.050, C['white'], 16); lathe(A, P[-1] + up * 0.004, (0, 0, -1), [(0, 0.052), (0.008, 0.054), (0.020, 0.054), (0.022, 0.045), (0.010, 0.043), (0.0095, 0.001)], [C['white']] * 4 + [C['dark']], 16, caps=False); lathe(A, (x, y, z - 0.004), up, [(0, 0.078), (0.010, 0.077), (0.014, 0.052)], C['white'], 18); [lathe(A, (x + 0.066 * math.cos(a), y + 0.066 * math.sin(a), z + 0.005), up, [(0, 0.006), (0.004, 0.005)], C['galv'], 6) for a in (0.8, 2.3, 3.9, 5.5)]
    # the grey box of plate along the house to port: two lids on their hinges, the hasps (batteries and the gas for the stove)
    xa, xb_ = 6.56, 7.12; y0_, y1_ = WY + 0.004, WY + 0.165; z = rdeck(6.8, 1.45); zt = z + 0.235; m = C['check']
    rbox(A, xa, xb_, y0_, y1_, z - 0.02, zt - 0.012, m, 0.006); rbox(A, xa - 0.008, xb_ + 0.008, y0_, y1_ + 0.010, zt - 0.014, zt, m, 0.004)
    for x in (xa + 0.15, xb_ - 0.15): obb(A, (x, y1_ + 0.004, zt - 0.050), (0.018, 0, 0), (0, 0.003, 0), (0, 0, 0.042), s, 0.001); lathe(A, (x, y1_ + 0.006, zt - 0.075), (0, 1, 0), [(0, 0.012), (0.010, 0.010), (0.012, 0.004)], s, 10); obb(A, (x, y0_ + 0.018, zt + 0.004), (0.030, 0, 0), (0, 0.012, 0), (0, 0, 0.004), s, 0.001)
    # rope: a hank of green on the rail forward, the mooring line's coil on the deck, its end turned up on the bitts
    L_ = fore_line(); _, at, l = stretch(L_, 0, 0.1); p = at(l * 0.40) + up * 0.36; t = (at(l * 0.40 + 0.05) - at(l * 0.40 - 0.05)).normalized(); w = V((t.y, -t.x, 0)); w = w if w.x < 0 or w.y < 0 else -w
    for k in range(9):
        a = 0.012 * (k - 4); r = 0.125 + 0.030 * hsh(k); d = 0.125 + 0.02 * hsh(k + 9); sweep(A, [p + t * (a * (1.5 if math.sin(q) < 0 else 0.7) + d * 0.55 * math.sin(q * 0.5) * math.cos(q * 0.5) * 2 * (1 if k % 2 else 0.8)) + w * (0.027 * math.cos(q) + (0.012 if k % 2 else 0.0)) + up * (-r + (r + 0.025) * math.cos(q)) for q in [2 * math.pi * j / 13 for j in range(13)]], 0.0095, C['green'], 5, closed=True)
    coil(A, (8.62, 0.70, rdeck(8.62, 0.70) + 0.002), 0.20, 0.0125, 6.4, C['green'], 22, 5, tail=(9.42, 0.352, rdeck(9.42, 0.35) + 0.060))
    for k in range(5): z = 0.050 + 0.024 * k; sweep(A, [b[0] + V((0.050 * math.cos(q), 0.050 * math.sin(q), z + 0.006 * q / 6.3)) for q in [2 * math.pi * i / 14 for i in range(14)]], 0.0120, C['green'], 6, closed=True)

def deck_fittings(A):
    """what stands on the decks and the cap besides"""
    hi = Q == 2; up = V((0, 0, 1)); s = C['steel']
    hold_hatch(A); tower(A); bulwark_inside(A); waist(A); capstan(A); exhaust(A); stern_gear(A); anchor_gear(A); rails(A)
    if not hi: return
    # the fuel filler in the deck to port by the step; the flush hatch over the rudder gear; the sockets the pound's boards stand in
    fx, fy = FIL, ybw(FIL) - 0.14; zf = ddeck(fx, fy); lathe(A, (fx, fy, zf), up, [(-0.003, 0.052), (0.006, 0.050), (0.009, 0.040), (0.007, 0.036), (0.011, 0.033), (0.012, 0.010)], s, 22); lathe(A, (fx, fy, zf + 0.0072), up, [(0, 0.0385), (0.0014, 0.0385)], C['red'], 22, caps=False); obb(A, (fx, fy, zf + 0.013), (0.024, 0, 0), (0, 0.0035, 0), (0, 0, 0.004), C['dark'], 0.001)
    hx, hy, r = 0.80, -0.05, 0.23
    F.loft(A, [[(x, y, ddeck(x, y) + h) for x, y in rrect(hx, hy, 2 * r + g, 2 * r + g, 0.05, 5)] for h, g in ((-0.002, 0.050), (0.006, 0.044), (0.008, 0.036))], lambda i: C['alu'], cap0=False, cap1=True); F.tread_plate(A, hx - r + 0.01, hx + r - 0.01, hy - r + 0.01, hy + r - 0.01, ddeck(hx, hy) + 0.0075, C['check'], pitch=0.070, L=0.034, w=0.008, h=0.0018, soft=True)
    for x in (2.14, 4.26):
        for sg in (1, -1): y = sg * 0.70; z = ddeck(x, y); obb(A, (x, y, z + 0.003), (0.050, 0, 0), (0, 0.040, 0), (0, 0, 0.004), s, 0.002); obb(A, (x, y, z + 0.0075), (0.026, 0, 0), (0, 0.012, 0), (0, 0, 0.0004), C['cabin'], 0.0001)
    # the pound's corrugated boards stowed on edge along the tower's inner side, lashed with green rope
    zb = z_deck(1.9) + 0.030; xi = lambda z: lerp(TWR[2], TWT[2], (z - z_deck(1.9)) / (Z_TW - z_deck(1.9)))
    for k in range(4): h = 0.40; y = TWR[2] - 0.026 - 0.026 * k; corrugated(A, (1.90 + 0.03 * hsh(k), y, zb + h / 2 + 0.004 * k), (1, 0, 0), 1.02, h, (0, -1, 0), C['alu'], 0.018, 4)
    for x in (1.58, 2.24): q = [V((x, TWR[2] + 0.012, zb - 0.004)), V((x, TWR[2] - 0.135, zb - 0.004)), V((x + 0.01, TWR[2] - 0.137, zb + 0.41)), V((x + 0.01, xi(zb + 0.45) - 0.004, zb + 0.44))]; sweep(A, bend(q, 0.012, 3), 0.0055, C['green'], 6)
    # the wash hose hung in its bights on the bulwark to port, its gun
    c = inn(3.30, 0.10, WT_ + 0.062, 1)
    for k in range(6): r1, r2 = 0.17 + 0.012 * hsh(k), 0.145 + 0.010 * hsh(k + 4); sweep(A, [V((c.x + r1 * math.sin(a), c.y - 0.008 - 0.013 * k, c.z - r2 + r2 * math.cos(a))) for a in [2 * math.pi * j / 18 for j in range(18)]], 0.0105, C['hose'], 7, closed=True)
    lathe(A, (c.x, c.y + 0.03, c.z + 0.016), (0, -1, 0), [(0, 0.022), (0.006, 0.020), (0.008, 0.009), (0.13, 0.009), (0.133, 0.014)], s, 12)


# ---------- the rig: on the roof the mast on its moulded foot, the platform, the topmast with the lights, the cargo boom over the hold; the mizzen on the tower ----------
MX, FZ = 6.42, 0.46                                             # the mast's middle; its foot's top over the roof
Z_PL, Z_TOP = WLE + 5.30, WLE + 8.42                            # the platform where the box mast ends; the topmast's end
RADX, Z_RAD = 7.16, WLE + 4.18                                  # the radar's platform before the mast (the open array on it goes clear of the mast)
FISH = (WLE + 6.42, WLE + 7.46)                                 # the fishing lights: the white, the red over it, a metre apart (rule 26 (c), annex I 2 (i))
FARM = 0.17                                                     # how far before the topmast they stand
def white_z(): return WLE + 8.52                                # the all-round light's lens on the topmast
BOOM = (3.30, WLE + 6.00)                                       # the cargo boom's head over the hold's hatch
STACK = (EXH[0] - 0.32, EXH[1], WLE + Z_ROOF + 0.33 + 0.24)     # where the smoke leaves the exhaust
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
def block(A, c, d, m, r=0.030, n=1):
    """a rope block: n sheaves between their cheeks, hanging from c along d (its sheaves turn athwart)"""
    c, d = V(c), V(d).normalized(); e = V((0, 1, 0)); e = (e - d * e.dot(d)).normalized(); w = d.cross(e); q = c + d * (r * 1.6); F.atorus(A, c + d * 0.010, w, 0.010, 0.0035, lambda t: C['steel'], seg=12, rseg=5)
    for k in range(n + 1): o = e * ((k - n / 2) * 0.016); obb(A, q + o, w * (r * 0.72), d * (r * 1.25), e * 0.0022, m, 0.001)
    lathe(A, q - e * (0.008 * n), e, [(0, r * 0.95), (0.004, r * 0.72), (0.016 * n - 0.004, r * 0.72), (0.016 * n, r * 0.95)], C['dark'], 14); return q
def bmast(z):
    """the box mast's half depth and half breadth at the height z: drawn in to its top"""
    t = (z - crown(MX, 0) - FZ) / (Z_PL - crown(MX, 0) - FZ); return lerp(0.115, 0.075, t), lerp(0.088, 0.062, t)

def mast(A):
    hi = Q == 2; g, s, w = C['galv'], C['steel'], C['mast']; zf = crown(MX, 0); up = V((0, 0, 1)); zt = zf + FZ; M_ = lambda z, x=0.0, y=0.0: V((MX + x, y, z))
    # the moulded foot: a low box drawn in to its top, a lip round it, the boom's bracket on its after end
    fx = MX - 0.10; R = lambda l, b, r, z, fol=0: [(x, y, crown(x, y) + z if fol else z) for x, y in rrect(fx, 0, l, b, r, {2:5, 1:1, 0:1}[Q])]
    if hi: F.loft(A, [R(1.06, 0.66, 0.10, -0.004, 1), R(1.02, 0.62, 0.09, 0.012, 1), R(0.98, 0.58, 0.08, 0.030, 1), R(0.84, 0.46, 0.06, zt - 0.045), R(0.90, 0.52, 0.06, zt - 0.035), R(0.90, 0.52, 0.06, zt - 0.010), R(0.88, 0.50, 0.06, zt)], lambda i: C['white'], cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.2 if mid.z > zt - 0.034 or mid.z < zt - 0.05 else -0.3)))
    else: F.loft(A, [R(1.00, 0.60, 0.06, -0.01, 1), R(0.86, 0.48, 0.05, zt)], lambda i: C['white'], cap0=False, cap1=True, out=lambda mid, cc: mid - cc)
    # the box mast, its edges broken; the topmast tube out of its top
    bx = lambda z, o=0.0: [(MX + a, b, z) for a, b in rr(0, 0, 2 * (bmast(z)[0] + o), 2 * (bmast(z)[1] + o), 0.022, 3 if hi else 1)]; zz = [zt - 0.01, zt + 0.9, Z_PL] if hi else [zt - 0.01, Z_PL]
    F.loft(A, [bx(z) for z in zz], lambda i: w, cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0)))
    if hi: F.loft(A, [bx(zt - 0.004, 0.060), bx(zt + 0.008, 0.060), bx(zt + 0.010, 0.030), bx(zt + 0.020, 0.004)], lambda i: w, cap0=False, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.6))); [lathe(A, M_(zt + 0.008, a * 0.150, b * 0.118), up, [(0, 0.011), (0.010, 0.011), (0.011, 0.006)], g, 6) for a in (-1, 1) for b in (-1, 1)]
    sweep(A, [M_(Z_PL - 0.02), M_(Z_PL + 1.55)], 0.030, w, 14 if hi else 4); sweep(A, [M_(Z_PL + 1.54), M_(Z_TOP)], 0.021, w, 12 if hi else 4)
    if Q: F.allround_lantern(A, (MX, 0, white_z()), C['lampW'], C['frame']); [F.allround_lantern(A, (MX + FARM, 0, z), C['lamp' + k], C['frame']) for z, k in ((FISH[0], 'W'), (FISH[1], 'R'))]
    # the platform where the topmast stands, the radar's bracket before the mast, the cross-tree with its uprights
    if Q:
        (rbox if hi else abox)(A, MX - 0.30, MX + 0.20, -0.17, 0.17, Z_PL - 0.006, Z_PL + 0.006, w, *((0.003,) if hi else ()))
        for z, l, h_ in ((Z_RAD, RADX - MX, 0.19),):
            x = MX + l; (rbox if hi else abox)(A, x - h_, x + h_, -h_, h_, z - 0.022, z - 0.012, w, *((0.003,) if hi else ()))
            for y in (-0.055, 0.055):
                sweep(A, [M_(z - 0.045, bmast(z)[0] - 0.01, y), V((x + h_ * 0.8, y, z - 0.040))], 0.018, w, 10 if hi else 3)
                if hi: sweep(A, [M_(z - 0.36, bmast(z)[0] - 0.01, y * 0.9), V((x - h_ * 0.2, y, z - 0.055))], 0.014, w, 9)
        sweep(A, [M_(WLE + 7.86, 0, -0.52), M_(WLE + 7.86, 0, 0.52)], 0.016, w, 10 if hi else 3)
    # the two legs from the platform down aft to the roof's after corners
    for sg in (1, -1) if Q else ():
        a, b = M_(Z_PL - 0.05, -0.24, 0.11 * sg), V((5.62, 0.93 * sg, 0)); b.z = crown(b.x, b.y); sweep(A, [a, b], 0.024, w, 12 if hi else 3)
        if hi: foot(A, b - up * 0.002, 0.056, w); obb(A, a + up * 0.018, (0.030, 0, 0), (0, 0.026, 0), (0, 0, 0.022), w, 0.004)
    # the cargo boom: a stout white tube from the bracket on the foot's after end up and aft over the hold, its head; the topping lift
    a = V((MX - 0.62, 0, zt + 0.10)); h = V((BOOM[0], 0, BOOM[1])); d = (h - a).normalized(); e = V((0, 1, 0)); n = d.cross(e).normalized(); n = n if n.z > 0 else -n
    if Q: sweep(A, [a + d * 0.05, h], 0.040, w, 16 if hi else 4)
    if not hi: return
    for z in (0.035, 0.135): obb(A, V((a.x + 0.045, 0, zt + z)), (0.075, 0, 0), (0, 0.040, 0), (0, 0, 0.006), w, 0.002)
    obb(A, V((a.x + 0.085, 0, zt + 0.075)), (0.007, 0, 0), (0, 0.055, 0), (0, 0, 0.085), w, 0.003); lathe(A, V((a.x, 0, zt + 0.015)), up, [(0, 0.012), (0.145, 0.012), (0.150, 0.007)], s, 10); lathe(A, a + d * 0.005, d, [(0, 0.014), (0.020, 0.040), (0.075, 0.046), (0.082, 0.041)], g, 16)
    lathe(A, h - d * 0.040, d, [(0, 0.041), (0.004, 0.046), (0.050, 0.046), (0.060, 0.030), (0.062, 0.010)], g, 18)
    for y in (-0.030, 0.030): obb(A, h + V((0, y, 0)) + n * 0.030 - d * 0.02, d * 0.030, e * 0.004, n * 0.045, g, 0.002)
    lathe(A, h + n * 0.055 - d * 0.02 - e * 0.036, e, [(0, 0.010), (0.072, 0.010)], g, 8); p_ = M_(Z_PL - 0.015, -0.27); clampring(A, h - d * 0.10, d, 0.040, g, 0.022)
    # its falls: from the head's blocks back down to the foot of the mast, green, as the photographs show them, each to its cleat
    for i, (y, o) in enumerate(((-0.045, 0.06), (-0.015, 0.09), (0.015, 0.09), (0.045, 0.06))):
        q = h - d * (0.10 + 0.05 * (i % 2)) - n * 0.046 + e * y; k = V((MX - 0.44 + 0.03 * i, (0.24 + 0.03 * (i % 2)) * (1 if y > 0 else -1), zt - 0.12 - 0.05 * (i % 2))); wire(A, q, k, C['green'], 0.0055, 0.010, 5)
    for sg in (1, -1):
        c = V((MX - 0.42, 0.262 * sg, zt - 0.17)); F.cleat(A, c - V((0, 0.012 * sg, 0)), (0, sg, 0), (0.2, 0, 1), 0.15, g)
        for j in range(3): sweep(A, [c + V((0, 0.030 * sg + 0.006 * j * sg, 0)) + V((0.036 * math.sin(2 * t), 0, 0.050 * math.cos(t))) for t in [2 * math.pi * i / 14 for i in range(14)]], 0.0050, C['green'], 5, closed=True)
        for j in range(4): sweep(A, [c + V((0.020 + (0.035 + 0.006 * j) * math.sin(t), 0.024 * sg + 0.004 * j * sg, -0.10 + 0.085 * math.cos(t) - 0.010 * j)) for t in [2 * math.pi * i / 12 for i in range(12)]], 0.0050, C['green'], 5, closed=True)      # the tail hung up in a hank
    q = block(A, h - n * 0.046 - d * 0.03, (0, 0, -1), C['alu'], 0.045, 2); k = V((q.x - 0.02, 0, WLE + 3.42)); wire(A, q + V((-0.030, 0, 0)), k + up * 0.10, C['green'], 0.0055)
    lathe(A, k + up * 0.11, (0, 0, -1), [(0, 0.007), (0.012, 0.018), (0.055, 0.026), (0.090, 0.026), (0.108, 0.011)], C['iron'], 14); sweep(A, [k, k - up * 0.03] + [k + V((0.028 * math.sin(t), 0, -0.062 + 0.028 * math.cos(t))) for t in [0.5 + 0.42 * j for j in range(11)]], 0.006, s, 8); wire(A, k + up * 0.02, a + d * 1.35 - n * 0.045, C['green'], 0.0045, 0.05, 7)      # the hook with its weight, hauled in clear of heads
    for y in (-0.020, 0.020): wire(A, h + n * 0.060 - d * 0.02 + e * y, p_ + e * y * 2.0, C['green'], 0.0055)
    q = block(A, p_ + up * 0.0, (h - p_), C['alu'], 0.034, 2)
    for sg in (1, -1): stay(A, V((6.84, 1.00 * sg, crown(6.84, 1.00))), M_(Z_PL - 0.04, -0.02, 0.09 * sg), s, 0.06)
    clampring(A, M_(Z_PL + 0.05), up, 0.030, g, 0.05); clampring(A, M_(Z_PL + 1.545), up, 0.027, g, 0.05); clampring(A, M_(WLE + 7.86), up, 0.021, g, 0.045)
    for z in FISH: obb(A, M_(z - 0.045, FARM / 2, 0), (FARM / 2, 0, 0), (0, 0.010, 0), (0, 0, 0.004), g, 0.001); clampring(A, M_(z - 0.045), up, 0.030 if z < Z_PL + 1.5 else 0.021, g, 0.030)
    # on the cross-tree: a whip on each end, the GPS mushroom, the AIS'; the reflector down the topmast's after side; two deck lights abaft the platform
    F.whip(A, M_(WLE + 7.87, 0, 0.51), 0.62, C['white'], r0=0.009, r1=0.004, m_foot=s, seg=10); F.whip(A, M_(WLE + 7.87, 0, -0.51), 0.48, C['white'], r0=0.009, r1=0.004, m_foot=s, seg=10); F.gps(A, M_(WLE + 7.87, 0, 0.26), C['white'], r=0.050, h=0.06, m_post=s); F.gps(A, M_(WLE + 7.87, 0, -0.27), C['white'], r=0.038, h=0.05, m_post=s)
    lathe(A, M_(Z_PL + 0.60, -0.070), up, [(0, 0.012), (0.006, 0.032), (0.40, 0.032), (0.406, 0.012)], C['white'], 16); [clampring(A, M_(q, -0.034), up, 0.034, s, 0.012) for q in (Z_PL + 0.70, Z_PL + 0.92)]
    for y in (-0.13, 0.13): flood(A, M_(Z_PL + 0.085, -0.26, y), (-1, 0.0, -1.0), C, w=0.115, h=0.055, dep=0.036); obb(A, M_(Z_PL + 0.030, -0.245, y), (0.010, 0, 0), (0, 0.018, 0), (0, 0, 0.026), s, 0.002)
    q = M_(WLE + 4.70, -bmast(WLE + 4.70)[0] - 0.045); obb(A, q, (0.045, 0, 0), (0, 0.070, 0), (0, 0, 0.105), C['white'], 0.012); obb(A, q + V((-0.047, 0, 0.02)), (0.003, 0, 0), (0, 0.050, 0), (0, 0, 0.055), C['alu'], 0.001); [obb(A, q + V((-0.051, 0, 0.02 + 0.020 * k_)), (0.001, 0, 0), (0, 0.045, 0), (0, 0, 0.005), C['dark'], 0.0004) for k_ in (-2, -1, 0, 1, 2)]      # the loudhailer on the mast's after side
    # the cables down its fore face in their straps, into the gland on the roof
    for i, y in enumerate((-0.022, -0.004, 0.015)):
        f = lambda z: M_(z, bmast(z)[0] + 0.007, y); sweep(A, [M_(Z_PL + 0.16, 0.034, y * 0.6), f(Z_PL - 0.03), f(WLE + 4.4), f(zt + 0.06), V((MX + 0.29, y, zt + 0.012)), V((MX + 0.345, y, zt - 0.05)), V((MX + 0.42, y * 0.6, zf + 0.03))], 0.0065, C['black'], 7)
    for z in (zt + 0.22, zt + 0.62, zt + 1.02, zt + 1.42, Z_PL - 0.12): obb(A, M_(z, bmast(z)[0] + 0.009, -0.003), (0.0075, 0, 0), (0, 0.032, 0), (0, 0, 0.007), C['black'], 0.002)
    lathe(A, V((MX + 0.42, 0, crown(MX + 0.42, 0) - 0.004)), up, [(0, 0.036), (0.014, 0.034), (0.034, 0.018)], C['black'], 14)
    for z in [zt + 0.30 + 0.34 * k for k in range(5) if zt + 0.30 + 0.34 * k < Z_PL - 0.10]:                                                    # steps up both sides of it
        for sg in (1, -1): y = bmast(z)[1]; sweep(A, bend([M_(z, -0.06, sg * y), M_(z, -0.06, sg * (y + 0.11)), M_(z, 0.06, sg * (y + 0.11)), M_(z, 0.06, sg * y)], 0.025, 3), 0.0085, g, 7)

def on_roof(A):
    """the searchlight on its yoke, the horns, the low rails along the roof's edges, the whips, the satellite compass, the stove's flue, the boat hook"""
    hi = Q == 2; s, g = C['steel'], C['alu']; up = V((0, 0, 1))
    if not hi:
        if Q:
            c = V((7.40, -0.34, crown(7.4, 0.34) + 0.26)); lathe(A, c - V((0.07, 0, 0)), (1, 0, 0), [(0, 0.09), (0.16, 0.115)], C['white'], 8)
            for sg in (1, -1): sweep(A, [(5.75, sg * 1.09, crown(5.7, 1.09)), (5.83, sg * 1.09, crown(5.7, 1.09) + 0.12), (7.05, sg * 1.09, crown(7, 1.09) + 0.12), (7.13, sg * 1.09, crown(7, 1.09))], 0.013, g, 3)
        return
    # the searchlight: a white drum on a tall fork (photo 03), its glass and the guard over it, the crank under
    c = V((7.40, -0.34, crown(7.40, 0.34))); lathe(A, c - up * 0.003, up, [(0, 0.068), (0.010, 0.067), (0.016, 0.034), (0.130, 0.030), (0.136, 0.042), (0.150, 0.042)], C['white'], 18); hc = c + up * 0.318; d = V((1, 0, -0.06)).normalized(); y_ = V((0, 1, 0)); t_ = d.cross(y_).normalized(); t_ = t_ if t_.z > 0 else -t_
    lathe(A, hc, d, [(-0.120, 0.020), (-0.114, 0.066), (-0.092, 0.096), (-0.050, 0.112), (0.0, 0.122), (0.050, 0.125), (0.055, 0.135), (0.080, 0.135), (0.084, 0.125), (0.074, 0.121)], C['white'], 28, caps=False); lathe(A, hc + d * 0.072, d, [(0.0, 0.122), (0.010, 0.085), (0.014, 0.002)], C['lens'], 28, caps=False); lathe(A, hc - d * 0.120, -d, [(0, 0.020), (0.004, 0.018), (0.006, 0.0005)], C['white'], 14, caps=False)
    for r in (0.040, 0.080): F.atorus(A, hc + d * 0.090, d, r, 0.0028, lambda a: C['galv'], seg=24, rseg=5)
    for k in range(3): a = math.pi * k / 3 + 0.26; e = y_ * math.cos(a) + t_ * math.sin(a); sweep(A, [hc + d * 0.080 - e * 0.128, hc + d * 0.090 - e * 0.06, hc + d * 0.090 + e * 0.06, hc + d * 0.080 + e * 0.128], 0.0030, C['galv'], 6)
    P_ = [c + up * 0.150 + y_ * (0.152 * math.sin(a)) + up * (0.168 - 0.152 * math.cos(a)) for a in [math.pi / 2 * (j / 7) for j in range(-7, 8)]]; sweep(A, P_, 0.010, C['white'], prof=[(-0.016, -0.004), (0.016, -0.004), (0.016, 0.004), (-0.016, 0.004)], up=(1, 0, 0))
    for sg in (1, -1): lathe(A, hc + y_ * (sg * 0.114), y_ * sg, [(0, 0.022), (0.032, 0.018), (0.046, 0.026), (0.056, 0.024), (0.058, 0.010)], C['frame'], 12)
    # the horns on one foot; the satellite compass; the VHF's long whips to starboard, one tall and one short
    q = V((7.42, 0.30, crown(7.42, 0.30))); obb(A, q + up * 0.030, (0.030, 0, 0), (0, 0.055, 0), up * 0.034, s, 0.006)
    for y, l in ((-0.030, 0.30), (0.030, 0.24)): horn(A, q + V((-0.02, y, 0.066)), l, C['chrome'])
    q = V((6.98, -0.66, crown(6.98, 0.66))); lathe(A, q, up, [(-0.003, 0.050), (0.006, 0.050), (0.010, 0.018), (0.14, 0.018)], s, 14); rr_ = lambda gg, h_: [q + V((a, b, h_)) for a, b in rr(0, 0, 0.13 - gg, 0.38 - gg, 0.055, 5)]; F.loft(A, [rr_(0.030, 0.135), rr_(0.006, 0.140), rr_(0.0, 0.155), rr_(0.008, 0.178), rr_(0.040, 0.190)], lambda i: C['white'], cap0=True, cap1=True)
    for x, y, h_ in ((7.28, -0.86, 2.55), (6.10, -0.98, 1.65)): q = V((x, y, crown(x, y))); F.whip(A, q - up * 0.01, h_, C['white'], r0=0.014, r1=0.005, m_foot=s, seg=12); lathe(A, q - up * 0.003, up, [(0, 0.045), (0.008, 0.044), (0.012, 0.024), (0.10, 0.022), (0.104, 0.015)], s, 16)
    # the low rails; the boat hook in its clips on the port one
    for sg in (1, -1):
        y = sg * 1.09; zz = lambda x: crown(x, 1.09); xs_ = (5.75, 6.22, 6.68, 7.13); P_ = [(xs_[0], y, zz(0)), (xs_[0], y, zz(0) + 0.115), (xs_[-1], y, zz(0) + 0.115), (xs_[-1], y, zz(0))]; sweep(A, bend(P_, 0.07, 5), 0.0125, g, 10)
        for x in xs_[1:-1]: sweep(A, [(x, y, zz(x)), (x, y, zz(x) + 0.115)], 0.0105, g, 8)
        for x in xs_: foot(A, (x, y, zz(x)), 0.030, g)
    y = 1.09 + 0.034; zz = crown(5, 1.09) + 0.115; sweep(A, [(5.45, y, zz), (7.24, y, zz)], 0.0145, C['wood'], 10)
    for x in (5.92, 6.98): sweep(A, bend([(x, 1.09, zz + 0.012), (x, y + 0.019, zz + 0.019), (x, y + 0.019, zz - 0.019), (x, 1.09, zz - 0.012)], 0.015, 3), 0.004, C['black'], 6)
    e = V((7.24, y, zz)); lathe(A, e - V((0.05, 0, 0)), (1, 0, 0), [(0, 0.0155), (0.055, 0.0165), (0.075, 0.010), (0.12, 0.005), (0.128, 0.002)], s, 12); sweep(A, bend([e + V((0.02, 0, -0.006)), e + V((0.055, 0, -0.045)), e + V((0.010, 0, -0.075)), e + V((-0.030, 0, -0.060))], 0.03, 4), 0.0055, s, 8)
    # the stove's flue: a galvanized pipe with a bend at its top, held to the mast's foot
    q = V((6.46, -0.76, crown(6.46, 0.76))); Z = 0.92; lathe(A, q - up * 0.004, up, [(0, 0.070), (0.008, 0.068), (0.022, 0.050), (0.034, 0.040)], C['galv'], 18); B = bend([q, q + up * Z, q + up * (Z + 0.10) + V((-0.16, 0, 0))], 0.075, 6); sweep(A, B, 0.038, C['galv'], 16, caps=False); d = (B[-1] - B[-2]).normalized(); lathe(A, B[-1] - d * 0.012, d, [(0, 0.040), (0.014, 0.041), (0.016, 0.034), (0.004, 0.033), (0.0035, 0.001)], [C['galv']] * 3 + [C['black']], 16, caps=False); clampring(A, q + up * 0.45, up, 0.038, C['galv'], 0.020); clampring(A, q + up * 0.10, up, 0.038, C['galv'], 0.012)

SAIL_Z = WLE + 3.42; SB = -0.86; SY = MIZ[1]                    # the riding sail's boom: its height, its after end; the sail's plane
def mizzen(A):
    """the mizzen on the root of the tower's arm: a tube, its legs down aft to the tower's top, the winch block and the green falls on it, the sail's boom"""
    hi = Q == 2; w, g, s = C['mast'], C['galv'], C['steel']; up = V((0, 0, 1)); zb = Z_TW - 0.012; X, Y = MIZ; M_ = lambda z, x=0.0, y=0.0: V((X + x, Y + y, z)); zt = WLE + 6.72; zh = WLE + 5.42
    sweep(A, [M_(zb), M_(zh)], 0.043, w, 16 if hi else 5); sweep(A, [M_(zh - 0.02), M_(zt)], 0.026, w, 12 if hi else 4)
    if not Q: return
    legs = [(M_(zh - 0.10, -0.02, 0.02), V((1.58, 1.54, Z_TW))), (M_(zh - 0.10, 0.02, 0.02), V((2.26, 1.54, Z_TW)))]
    for a, b in legs: sweep(A, [a, b], 0.024, w, 12 if hi else 3)
    sweep(A, [M_(SAIL_Z, -0.06), V((SB, SY, SAIL_Z))], 0.030, w, 14 if hi else 4)                     # the boom
    if not hi: return
    for _, b in legs: lathe(A, b - up * 0.013, up, [(0, 0.055), (0.012, 0.054), (0.016, 0.030)], w, 16)
    lathe(A, M_(zb - 0.002), up, [(0, 0.092), (0.012, 0.092), (0.014, 0.056), (0.050, 0.046)], w, 20); [lathe(A, M_(zb + 0.010, 0.072 * math.cos(a), 0.072 * math.sin(a)), up, [(0, 0.009), (0.009, 0.009), (0.010, 0.005)], g, 6) for a in (0.8, 2.4, 3.9, 5.5)]
    clampring(A, M_(zh - 0.09), up, 0.043, g, 0.05); lathe(A, M_(zh - 0.022), up, [(0, 0.046), (0.020, 0.046), (0.034, 0.027)], w, 16); lathe(A, M_(zt - 0.002), up, [(0, 0.030), (0.010, 0.030), (0.016, 0.012)], g, 12)
    for z in (SAIL_Z - 0.035, SAIL_Z + 0.035): clampring(A, M_(z), up, 0.043, g, 0.016); obb(A, M_(z, -0.062), (0.026, 0, 0), (0, 0.022, 0), (0, 0, 0.005), g, 0.002)
    lathe(A, M_(SAIL_Z - 0.055, -0.072), up, [(0, 0.008), (0.110, 0.008), (0.114, 0.012), (0.120, 0.012)], s, 10); lathe(A, V((SB, SY, SAIL_Z)), (-1, 0, 0), [(-0.05, 0.031), (-0.046, 0.036), (0.004, 0.036), (0.010, 0.020)], g, 14)
    # the falls on it: four parts of green rope from the head down to the tower's top and the boom's end
    hd = lambda k: M_(zh + 0.36 - 0.11 * k, -0.035)
    for k, (a, b) in enumerate(((hd(0), V((SB + 0.06, SY, SAIL_Z + 0.036))), (hd(1), V((1.62, SY + 0.30, Z_TW + 0.03))), (hd(1) + V((0.07, 0, 0)), V((2.16, SY + 0.14, Z_TW + 0.03))), (hd(2) + V((0.07, 0.02, 0)), V((2.20, SY + 0.28, Z_TW + 0.03))))): wire(A, a, b, C['green'], 0.0052, 0.006, 3); k and lathe(A, b - up * 0.030, up, [(0, 0.016), (0.012, 0.014), (0.016, 0.007), (0.034, 0.007)], g, 10)
    for k in (0, 1, 2): q = hd(k); clampring(A, M_(q.z + 0.02), up, 0.026, g, 0.020)
    block(A, hd(1) + V((0.0, 0, 0.0)), (-0.35, 0.1, -1), C['alu'], 0.030, 2); q = V((SB + 0.28, SY, SAIL_Z - 0.032)); clampring(A, q + up * 0.032, (1, 0, 0), 0.030, g, 0.020); block(A, q, (0, 0, -1), C['alu'], 0.028, 1); k_ = cap_at(0.10, 1, 0.055); wire(A, q - up * 0.05, k_ + up * 0.03, C['green'], 0.0052); eye_plate(A, k_, s, V((1, 0.2, 0)))          # the sheet down to the stern's cap
    stay(A, V((2.20, 1.18, Z_TW - 0.002)), M_(zh + 0.62, 0.0, 0.02), s, 0.03)

def sail_set(fine=True):
    """the riding sail set on the mizzen: blue, its luff on the mast, its foot on the boom, a short gaff at its head"""
    A = Acc('sail'); X = MIZ[0] - 0.050; P3 = lambda x, z: (x, SY, z); w = C['mast']; hd, pk = (X, WLE + 5.28), (0.62, WLE + 5.98)
    F.sail(A, P3(X, SAIL_Z + 0.09), P3(SB + 0.10, SAIL_Z + 0.09), P3(*pk), P3(*hd), C['sail'], C['sailedge'], m_seam=C['sailseam'], belly=0.10, panels=5, fine=fine, side=(0, -1, 0))
    acyl(A, (X - 0.02, SY, hd[1] + 0.05), (pk[0] - 0.10, SY, pk[1] + 0.05), 0.024, lambda q: w, seg=10); acyl(A, (X + 0.045, SY, WLE + 6.55), (1.25, SY, 0.5 * (hd[1] + pk[1]) + 0.11), 0.0055, lambda q: C['green'], seg=5)
    return A.done(80)
def sail_furled(fine=True):
    """the sail rolled up on its boom, uneven under its lashings, a corner hanging, the gaff on top of it"""
    A = Acc('sailf'); x0, x1 = MIZ[0] - 0.14, SB + 0.16; n, m = (26, 14) if fine else (8, 6); zb = SAIL_Z + 0.045; T = [0.10, 0.27, 0.44, 0.61, 0.78, 0.93]
    def r(t): pinch = min(1.0, min(abs(t - q) for q in T) / 0.055); return (0.055 + 0.085 * math.sin(math.pi * min(1.0, 0.12 + t * 0.80)) ** 0.8) * (0.62 + 0.38 * ss(0, 1, pinch))
    rings = [[(lerp(x0, x1, t), SY + r(t) * 0.92 * math.cos(a) * (1 + 0.10 * math.sin(3 * a + 9 * t)), zb + r(t) * (0.55 + 0.95 * math.sin(a) + 0.10 * math.sin(4 * a + 7 * t))) for a in [2 * math.pi * k / m for k in range(m)]] for t in [i / n for i in range(n + 1)]]
    F.loft(A, rings, lambda i: C['sail'], cap0=True, cap1=True)
    for t in T: F.atorus(A, (lerp(x0, x1, t), SY, zb + r(t) * 0.55), (1, 0, 0), r(t) * 0.99 + 0.008, 0.0065, lambda a: C['rope'], seg=14, rseg=4)
    acyl(A, (x0 + 0.02, SY + 0.03, zb + 0.235), (lerp(x0, x1, 0.60), SY + 0.02, zb + 0.255), 0.022, lambda q: C['mast'], seg=10)
    return A.done(60)


# ---------- the dirt: where water, rubber, soot, fish and rust leave their marks (skitt.py) ----------
def dirt():
    """the runs and the stains, as on the boats' photographs: black from the rubber fender down the ochre, brown and green out of the freeing slots, blood
    and slime under the waist, the exhaust's soot on the roof's edge and the wall, rust from the capstan and the rails' feet; on the white from under the
    cap and the ledge, off the windows' frames and the brim; the brown and green line at the water; inside on the bulwark and the deck. Nothing on the
    name or the mark"""
    D = Skitt('dirt', wear, Q == 2, 0.088); D.rag = 0.4; D.many = 0.6; H_, W_, B_, K_ = C['hull'], C['white'], C['band'], C['deck']; bt = lambda x: paint_line(x, Z_BT); at_ = lambda x: paint_line(x, Z_AF); fd = lambda x: zs(x) - FEND_H - 0.004
    mk = lambda p: C['af'] if p.z < at_(p.x) else C['boot'] if p.z < bt(p.x) else H_
    def on(sg):
        """the hull under the fender at x, z: the moulding under the ribbon with it (off)"""
        return lambda x, z, o: skin(min(max(x, 0.004), stem_x(z) - 0.035), z, sg, o)
    def tp(sg):
        """the topsides over the fender: v the height"""
        return lambda x, z, o: topside(min(max(x, 0.004), XF - 0.05), z, sg, o)
    XC = (next(x for x in (0.0005 * k for k in range(1, 2000)) if y_at(x, bt(x)) > 1.44), 0.46)                                      # the stern's corner at the waterline
    wm = lambda p: B_ if LEDGE[0] - 0.005 <= p.z - zs(min(max(p.x, 0.0), XF)) <= LEDGE[1] + 0.008 else W_                    # the ledge's own paint, where a run goes over it
    kn = lambda x: [z_kn(x) + 0.0046, z_kn(x) - 0.0004]; fl = lambda x: bt(x) + 0.004; lg = lambda x: [zs(x) + q for q in (0.036, 0.095, LEDGE[0] - 0.004, LEDGE[0] + 0.004, LEDGE[1] - 0.003, LEDGE[1] + 0.007)]
    slot = lambda x: any(abs(x - q) < SLOT[0] / 2 + 0.05 for q in SLOTS); inm = lambda x: MARKS[0] - 0.16 < x < MARKS[1] + 0.16
    for sg in (1, -1):
        at, a2 = on(sg), tp(sg); e = 11.0 if sg > 0 else 0.0
        # the ochre: black from the rubber (most amidships, few on the bow), the dark line under the knuckle, the growth at the water
        for a, b in ((0.25, SLOTS[0] - 0.24), (SLOTS[0] + 0.24, SLOTS[1] - 0.24), (SLOTS[1] + 0.24, SLOTS[2] - 0.24), (SLOTS[2] + 0.24, 7.2)): D.fringe(at, a, b, fd, 4.0, 0.46, 'svart', 0.46, H_, 1 + e + a, 0.0065, (), -0.04, cuts=kn, floor=fl)
        D.fringe(at, 7.2, 9.9, fd, 2.2, 0.42, 'svart', 0.38, H_, 14 + e, 0.0060, (), -0.05, cuts=kn, floor=fl); D.fringe(at, 2.0, 7.4, lambda x: z_kn(x) - 0.004, 2.4, 0.24, 'grums', 0.38, H_, 2 + e, 0.0065, (), -0.03, floor=fl)
        w0 = lambda x: bt(x) + 0.0015; rise = lambda x: 0.030 + 0.090 * ss(6.6, 9.2, x) + 0.028 * ss(1.4, 0.1, x)
        D.tide(at, XC[1], 9.42, w0, rise, 'te', 0.60, H_, 4 + e); D.tide(at, XC[1], 7.2, w0, lambda x: 0.028, 'groent', 0.58, H_, 5 + e)
        tb = [XC[0] + (XC[1] - XC[0]) * (k / 60) ** 2 for k in range(61)]; pt = [skin(x, w0(x), 1, 0.0)[0] for x in tb]; ar = [0.0]; [ar.append(ar[-1] + (q - p).length) for p, q in zip(pt, pt[1:])]
        x_at = lambda u: next(lerp(tb[k], tb[k + 1], (u - ar[k]) / max(1e-9, ar[k + 1] - ar[k])) for k in range(60) if u <= ar[k + 1] + 1e-6)                    # round the stern's corner by the length along the skin, not by x: there the plate bends away under the band
        for q, (kd, k, h_) in enumerate((('te', 0.60, 0.055), ('groent', 0.58, 0.028))): D.tide(lambda u, z, o: at(x_at(max(0.0, u)), z, o), 0.0, ar[-1], lambda u: w0(x_at(max(0.0, u))), lambda u, h_=h_: h_, kd, k, H_, 6 + e + q, step=0.018)
        for i, (x, l, k) in enumerate(((10.02, 0.66, 0.50), (9.90, 0.40, 0.42), (10.10, 0.30, 0.40))): D.run(at, x, zs(x) - 0.62, l, 0.014, 'rust' if i == 0 else 'grums', k, H_, 50 + i + e, -0.05, cuts=kn(x))    # what the chain and the anchor bring up
        # out of the freeing slots: fish water, grime and green, most where the work is, pale streaks of salt beside them
        for i, x0 in enumerate(SLOTS):
            for j in range(7 if i else 4):
                x = x0 + SLOT[0] * (hsh(i * 3.1 + j * 1.7 + e) - 0.5) * 0.9; kd = ('blod' if (sg < 0 and i and j % 3 == 0) else 'groent' if j % 4 == 1 else 'salt' if j == 6 else 'grums'); u = SLOT[2][1] if j % 3 else SLOT[2][0]
                z = zs(x0) - u - SLOT[1] / 2 - 0.018; l = (0.20 + 0.46 * hsh(i * 7.3 + j * 2.9 + e) ** 1.2) if j % 3 else 0.050; D.run(at, x, z, l, 0.010 + 0.008 * hsh(j + e), kd, 0.68, H_, 90 + i * 9 + j + e, -0.03, 0.25 if j == 1 else 0.0, kn(x), floor=fl(x))
        for i in range(11): x = 0.7 + 8.4 * hsh(i * 2.7 + e); slot(x) or D.run(at, x, fd(x), 0.10 + 0.22 * hsh(i * 1.3 + e), 0.0045, 'rust', 0.48, H_, 130 + i + e, -0.02, cuts=kn(x), floor=fl(x))      # and rust from the screws under the rubber
        # the white: under the cap's rolled edge down over the ledge, from the rails' feet and the cleats, off the ledge itself; grime along the fender
        for a, b, n_, l in ((0.5, 3.5, 3.6, 0.26), (3.95, 5.0, 3.0, 0.10), (6.3, MARKS[0] - 0.14, 3.0, 0.42), (MARKS[1] + 0.14, 9.9, 2.4, 0.48)): D.fringe(a2, a, b, lambda x, sg=sg: cap(x, sg) - 0.030, n_, l, 'grums', 0.42, wm, 230 + a + e, 0.0065, (), -0.02, cuts=lg, floor=lambda x: zs(x) + 0.044)
        for a, b in ((0.2, 6.0), (6.0, 10.1)): D.fringe(a2, a, b, lambda x: zs(x) + LEDGE[0] - 0.006, 3.2, 0.075, 'grums', 0.44, W_, 240 + a + e, 0.0060, (), 0.0, cuts=lambda x: [zs(x) + 0.095], floor=lambda x: zs(x) + 0.040)
        D.tide(a2, 0.46, 10.2, lambda x: zs(x) + 0.0385, lambda x: 0.026, 'grums', 0.42, W_, 250 + e); D.tide(a2, 0.46, MARKS[0] - 0.05, lambda x: zs(x) + LEDGE[1] + 0.008, lambda x: 0.018, 'grums', 0.36, W_, 252 + e); D.tide(a2, MARKS[1] + 0.05, 10.0, lambda x: zs(x) + LEDGE[1] + 0.008, lambda x: 0.018, 'grums', 0.36, W_, 253 + e)
        for i, (x, h) in enumerate(PORTS):
            for j, dx in enumerate((-0.10, 0.02, 0.09)): D.run(a2, x + dx, zs(x) + h - 0.112 - 0.018 * (j == 1), 0.10 + 0.13 * hsh(i * 3 + j + e), 0.0065, 'rust' if j == 1 else 'svart', 0.46, wm, 260 + 3 * i + j + e, 0.0, cuts=lg(x), floor=zs(x) + 0.044)
    P_, R_ = on(1), on(-1); T_ = tp(-1)
    # the fish: where the line and the nets come in over the starboard waist, and at the tub and the bench aft of it
    for a, b, k, q, n in ((3.90, 5.05, 0.76, 80, 15), (1.5, 2.6, 0.50, 60, 8)):
        for i in range(n):
            x = a + (b - a) * (i + hsh(i * 1.7 + q)) / n; kd = 'blod' if i % 3 else 'grums'; u = 0.10 + 0.55 * hsh(i * 5.1 + q) ** 1.5; w_ = 0.008 + 0.008 * hsh(i + q); zc = cap(x, -1) - (0.120 if a > 3 else 0.034)
            D.run(T_, x, zc, zc - zs(x) - 0.044, w_, kd, k * (0.5 + 0.45 * hsh(i * 3 + q)), wm, q + i, 0.0, cuts=lg(x), fork=False)
            if not slot(x): D.run(R_, x, fd(x), u, w_, kd, k * (0.6 + 0.4 * hsh(i * 3 + q)), H_, q + 20 + i, -0.02, cuts=kn(x), floor=fl(x))
    # the outlets in the sides, each with its salt rim to the water
    for i, (x, sg, h, r) in enumerate(OUTS): z = WLE + h - r - 0.014; D.outlet(on(sg), x, z, max(0.04, z - WL + 0.02), 0.014 + 0.3 * (r - 0.016), ('grums', 'te', 'te', 'te', 'grums')[i], 0.62, mk, 3 + i, -0.02, [bt(x), at_(x)] + kn(x), WL)
    # the stern, followed by the half-breadth: black from the fender, brown from the ladder's fastenings, the setting port's slime down the white and the ochre
    S_ = lambda y, z, o: skin(max(0.004, stern_x(y, z)), z, 1 if y > 0 else -1, o); U_ = lambda y, z, o: topside(max(0.004, stern_x(y, zs(0.0))), z, 1 if y > 0 else -1, o); nm = lambda y: abs(y) < STERN[0] + 0.05
    for a, b in ((-1.45, -SLOT_A - 0.22), (-SLOT_A + 0.22, -STERN[0] - 0.05), (STERN[0] + 0.05, SLOT_A - 0.22), (SLOT_A + 0.22, 1.45)): D.fringe(S_, a, b, lambda y: fd(0.05), 6, 0.42, 'svart', 0.46, H_, 93 + a, 0.0065, (), 0.0, floor=lambda y: bt(0.0) + 0.02, cuts=lambda y: kn(0.0))
    D.fringe(S_, -STERN[0], STERN[0], lambda y: fd(0.05), 5, 0.16, 'svart', 0.36, H_, 99, 0.0060, (), 0.0, floor=lambda y: zs(0.0) - STERN[2] + 0.03, cuts=lambda y: [])
    for sg in (1, -1):
        D.tide(S_, *((0.02, 1.45) if sg > 0 else (-1.45, -0.02)), lambda y: bt(0.05) + 0.0015, lambda y: 0.055, 'te', 0.58, H_, 97 + sg)
        for j in range(4): y = sg * (SLOT_A + SLOT[0] * (hsh(j * 2.7 + sg) - 0.5) * 0.8); D.run(S_, y, zs(0.0) - SLOT[2][1] - SLOT[1] / 2 - 0.018, 0.16 + 0.26 * hsh(j * 1.9 + sg), 0.012, ('grums', 'groent', 'grums', 'rust')[j], 0.62, H_, 301 + j + sg, 0.0, cuts=kn(0.0), floor=bt(0.0) + 0.02)
    for i, y in enumerate((LAD - LAD_W, LAD + LAD_W)): D.run(S_, y, zs(0.0) - 0.165, 0.30, 0.009, 'rust', 0.62, H_, 111 + i, fork=False, cuts=kn(0.0)); D.run(S_, y, WL + 0.175, 0.14, 0.009, 'rust', 0.62, mk, 113 + i, cuts=[bt(0.0), at_(0.0)])
    for i in range(8): y = lerp(SPORT[0], SPORT[1], (i + hsh(i * 1.7)) / 8); z = WLE + SPORT[2] - 0.045; D.run(U_, y, z, z - zs(0.0) - 0.044, 0.010 + 0.006 * hsh(i), 'groent' if i % 3 == 0 else 'grums', 0.62, wm, 121 + i, 0.0, cuts=lg(0.0), fork=False)
    for i, y in enumerate((-1.35, -1.12, 0.05, 0.22, 0.45, 1.05, 1.30)): D.run(U_, y, cap(0.0) - 0.032, 0.14 + 0.16 * hsh(i), 0.0070, ('grums', 'rust')[i % 2], 0.42, wm, 131 + i, 0.0, cuts=lg(0.0), floor=zs(0.0) + 0.044)
    # the house: black from the corners of the windows' frames, off the grab rails' feet; the exhaust's soot on the wall and under the brim
    z0, zs_, zh_, zr_ = wh_z(); zf = lambda x: z_floor(x) if x < X_S2 else rdeck(x, WY)
    for sg in (1, -1):
        T = lambda x, z, o, sg=sg: (V((x, sg * (WY + o), z)), V((0, sg, 0))); e = 7.0 * sg
        for i, x in enumerate((6.67, 6.76, 6.90, 7.05, 7.15)): D.run(T, x, zs_ - 0.048, 0.08 + 0.22 * hsh(i * 1.9 + e), 0.0075, 'svart', 0.44, W_, 30 + i + e, floor=(zs_ - 0.120 if sg > 0 or x > 6.88 else zf(x) + 0.02))
        for i, (x, z) in enumerate(((5.72, WLE + 1.722), (5.72, WLE + 2.422), (6.44 if sg > 0 else 6.90, zs_ - 0.172), (7.16, zs_ - 0.172))): D.run(T, x, z, 0.10 + 0.18 * hsh(i * 2.2 + e), 0.0055, 'rust', 0.46, W_, 40 + i + e, floor=zf(x) + (0.26 if sg > 0 and x > 6.5 else 0.02))
        for i in range(5): x = 5.70 + 0.62 * hsh(i * 2.3 + e); D.run(T, x, zr_ - 0.075, 0.18 + 0.40 * hsh(i * 1.4 + e), 0.0065, 'grums', 0.36, W_, 47 + i + e, floor=zf(x) + 0.02)
        for a, b, zf_ in ((WX0 + RC + 0.01, X_S1 - 0.01, Z_S[0]), (X_S1 + 0.01, X_S2 - 0.01, Z_S[1])): D.tide(T, a, b, lambda x, q=zf_: q + 0.014, lambda x: 0.050, 'grums', 0.46, W_, 45 + e + a)
        D.tide(T, X_S2 + 0.02, 6.50 if sg > 0 else 7.18, lambda x: zf(x) + 0.014, lambda x: 0.036, 'grums', 0.42, W_, 46 + e)
    X_ = lambda y, z, o: (V((WX0 - o, y, z)), V((-1, 0, 0))); fl_ = z_deck(WX0) + 0.02
    for i, (y, z, l, kd, k) in enumerate(((-0.24, zs_ - 0.048, 0.40, 'svart', 0.44), (-0.33, zs_ - 0.048, 0.22, 'svart', 0.42), (-0.60, zs_ - 0.048, 0.50, 'svart', 0.44), (0.80, zs_ - 0.048, 0.34, 'svart', 0.44), (0.98, zs_ - 0.048, 0.46, 'svart', 0.44), (-0.075, WLE + 1.290, 0.20, 'rust', 0.5), (0.785, WLE + 1.290, 0.16, 'rust', 0.5),
                                       (-1.02, WLE + 1.62, 0.40, 'grums', 0.46), (-1.08, WLE + 1.62, 0.30, 'rust', 0.44), (-0.17, WLE + 0.945, 0.20, 'grums', 0.45), (1.10, WLE + 1.90, 0.60, 'svart', 0.40), (1.14, WLE + 2.60, 0.70, 'svart', 0.46))): D.run(X_, y, z, l, 0.0075, kd, k, W_, 140 + i, floor=fl_)
    for i, (y, z, r, k) in enumerate(((1.10, WLE + 2.74, 0.10, 0.34), (1.06, WLE + 2.55, 0.08, 0.24), (1.14, WLE + 1.05, 0.07, 0.24))): D.patch(X_, y, z, r, 'svart', k, W_, 155 + i, 0.7, 1.4)
    for a, b in ((-WY + RC + 0.01, DOOR[0] - 0.06), (DOOR[1] + 0.06, WY - RC - 0.01)): D.tide(X_, a, b, lambda y: ddeck(WX0, y) + 0.014, lambda y: 0.080, 'grums' if a > 0 else 'rust', 0.48, W_, 160 + a)
    # soot on the roof at the after corner to port, where the exhaust goes by; grime round the mast's foot
    Rf = lambda x, y, o: (V((max(x, WX0 - OVER + 0.13), y, crown(max(x, WX0 - OVER + 0.13), y) + o)), V((0, 0, 1)))
    for i, (x, y, r, k, sx, sy) in enumerate(((5.60, 0.96, 0.13, 0.42, 1.0, 1.0), (5.72, 0.80, 0.12, 0.30, 1.2, 0.9), (5.90, 0.98, 0.10, 0.24, 1.4, 0.7), (5.62, 0.60, 0.09, 0.20, 1.0, 1.1))): D.patch(Rf, x, y, r, 'svart', k, W_, 181 + i, sx, sy, 11)
    # off the brim's upper edge down its face: the roof's rain takes the grime with it (none over the name)
    if Q == 2:
        from mathutils.bvhtree import BVHTree
        o = next((o for o in bpy.data.objects if o.name.startswith('fit')), None)
        if o:
            ms = [m.name.split('.')[0] if m else '' for m in o.data.materials]; fs = [list(p.vertices) for p in o.data.polygons if ms[p.material_index] == 'band' and p.center.z > zr_ - 0.05]; tr = BVHTree.FromPolygons([v.co for v in o.data.vertices], fs) if fs else None
            def face_at(ax, sg):
                def f(u, z, o_):
                    a, d = ((V((u, sg * 3.0, z)), V((0, -sg, 0))) if ax == 'y' else (V((sg * 3.0 + WM, u, z)), V((-sg, 0, 0)))); h, n, _, _ = tr.ray_cast(a, d)
                    if h is None: return a + d * (3.0 - WY), -d
                    n = n if n.dot(d) < 0 else -n; return h + n * o_, n
                return f
            if tr:
                for sg in (1, -1): D.fringe(face_at('y', sg), 5.45, 7.10, zr_ + BRIM_H - 0.030, 9, 0.50, 'svart' if sg > 0 else 'grums', 0.62, B_, 171 + sg, 0.0065, (), 0.0, floor=zr_ + 0.02)
                D.fringe(face_at('x', -1), -1.0, 1.0, zr_ + BRIM_H - 0.030, 9, 0.50, 'grums', 0.62, B_, 175, 0.0065, (), 0.0, floor=zr_ + 0.02); [D.fringe(face_at('x', 1), *sorted((sg * (NAME_W + 0.04), sg * 0.92)), zr_ + BRIM_H - 0.030, 9, 0.45, 'grums', 0.58, B_, 176 + sg, 0.006, (), 0.0, floor=zr_ + 0.02) for sg in (1, -1)]
    # the tower: grime down its sides from the arm and the pipes, rust from the rungs
    z1 = z_deck(1.9); yi = lambda z: lerp(TWR[2], TWT[2], (z - z1) / (Z_TW - z1)); xf = lambda z: lerp(TWR[1], TWT[1], (z - z1) / (Z_TW - z1)); xa = lambda z: lerp(TWR[0], TWT[0], (z - z1) / (Z_TW - z1))
    Ti = lambda x, z, o: (V((x, yi(z) - o, z)), V((0, -1, 0.05)).normalized()); Tf = lambda y, z, o: (V((xf(z) + o, y, z)), V((1, 0, 0.06)).normalized()); Ta = lambda y, z, o: (V((xa(z) - o, y, z)), V((-1, 0, 0.1)).normalized())
    for i in range(9): x = lerp(1.62, 2.24, hsh(i * 1.9)); D.run(Ti, x, Z_TW - 0.06 if not 1.90 < x < 2.28 else WLE + 1.49, 0.20 + 0.45 * hsh(i * 3.3), 0.0085, ('grums', 'svart', 'rust')[i % 3], 0.46, W_, 310 + i, floor=(WLE + 2.02 if not 1.90 < x < 2.28 and x > 1.4 else z1 + 0.05))
    for i, t in enumerate((0.20, 0.33, 0.46, 0.59, 0.72, 0.85)):
        for y in (1.17, 1.43): D.run(Tf, y, lerp(z1, Z_TW, t) - 0.012, 0.10 + 0.20 * hsh(i * 2.1 + y), 0.0060, 'rust', 0.50, W_, 330 + i + y, floor=z1 + 0.04)
    for i in range(5): D.run(Ta, lerp(1.18, 1.55, i / 4), Z_TW - 0.06, 0.25 + 0.5 * hsh(i * 2.9), 0.0085, 'grums', 0.44, W_, 340 + i, floor=z1 + 0.06)
    if Q < 2: return D.done()
    # inside the bulwark: grime from the cap down to the deck, blood by the tub and the hauler, never over a slot or a batten
    for sg in (1, -1):
        def I_(x, z, o, sg=sg):
            u = cap(x, sg) - z; p = inn(x, u, WT_ + 0.004 + o, sg); q = inn(x + 0.02, u, WT_ + 0.004, sg); t = V((q.x - p.x, q.y - p.y, 0)); n = V((t.y, -t.x, 0)).normalized(); n = n if n.y < 0 else -n; return V((p.x, sg * p.y, p.z)), V((n.x, sg * n.y, 0))
        e = 5.0 * sg; lo = lambda x: zs(x) - SLOT[2][0] + SLOT[1] / 2 + 0.050 if slot(x) else z_deck(x) + 0.055
        for a, b, k, n in ((3.95, 5.05, 0.58, 12), (2.6, 3.6, 0.50, 7), (1.3, 2.4, 0.50, 8)) if sg < 0 else ((2.75, 4.2, 0.34, 6),):
            for i in range(n): x = a + (b - a) * (i + hsh(i * 2.3 + a)) / n; zt = cap(x, sg) - (0.135 if sg < 0 and a > 3.7 else 0.262); D.run(I_, x, zt, max(0.05, zt - lo(x)), 0.008 + 0.007 * hsh(i * 1.1 + a), 'blod' if i % 3 else 'grums', k, W_, 210 + i + a, 0.0, floor=lo(x))
        for a, b in ((0.60, 0.98), (1.42, 2.72), (3.17, 4.32), (4.78, 5.45)):
            if sg > 0 and b < 3: continue
            D.tide(I_, a, b, lambda x: z_deck(x) + 0.056, lambda x: 0.045, 'grums', 0.46, W_, 230 + e + a)
    # on the cap and the deck: blood and slime where the fish lie, long scuffs where the boxes are dragged to the hatch, rust round the capstan and the bitts
    cap_ = lambda u, v, o: (V((u, v, cap_at(u, -1 if v < 0 else 1).z + o)), V((0, 0, 1)))
    for i, (x, sg, r, k) in enumerate(((2.60, -1, 0.030, 0.4), (2.05, -1, 0.032, 0.45), (1.70, -1, 0.028, 0.4), (3.30, -1, 0.030, 0.4), (3.10, 1, 0.028, 0.35), (4.05, 1, 0.028, 0.3))): D.patch(cap_, x, sg * (gunwale_y(x, sg) - 0.002), r, 'blod' if i < 4 else 'grums', k, W_, i * 2.7, 1.6, 0.6)
    dk = lambda u, v, o: (V((u, v, ddeck(u, v) + 0.0015 + o)), V((0, 0, 1)))
    for i in range(34):
        q = hsh(i * 2.1); a, b, y0, y1 = ((4.1, 5.0, -1.55, -0.65), (2.7, 3.8, -1.55, -0.78), (1.45, 2.3, -1.25, -0.40), (3.9, 4.6, -1.60, -0.95))[i % 4]; x = lerp(a, b, q); y = lerp(y0, y1, hsh(i * 4.3)); D.patch(dk, x, y, 0.016 + 0.046 * hsh(i * 1.3) ** 2, 'blod' if i % 5 else 'salt', 0.62 if i % 5 else 0.40, K_, i * 1.9, 1.2, 0.9)
    for i in range(12): x = 0.55 + 4.7 * hsh(i * 3.9); sg = 1 if i % 2 else -1; (sg > 0 and x < 2.6) or D.patch(dk, x, sg * (ybw(x, sg) - 0.10 - 0.12 * hsh(i)), 0.06 + 0.06 * hsh(i * 2.2), 'grums' if i % 3 else 'rust', 0.42, K_, 50 + i, 1.9, 0.5)
    for i in range(5): a = 0.9 + 1.26 * i + 1.1 * hsh(i + 4); q = 0.150 + 0.045 * hsh(i * 3.1); D.patch(dk, CAPSTAN[0] - 0.02 + q * math.cos(a), CAPSTAN[1] + q * math.sin(a), 0.060 + 0.055 * hsh(i), 'rust', 0.55, K_, 70 + i, 1.3, 1.0)
    fk = lambda u, v, o: (V((u, v, rdeck(u, abs(v)) + 0.0015 + o)), V((0, 0, 1)))
    for i, (x, y, r, kd) in enumerate(((9.12, -0.30, 0.055, 'rust'), (9.30, 0.02, 0.060, 'rust'), (8.92, 0.22, 0.040, 'rust'), (9.55, -0.10, 0.050, 'te'), (9.43, 0.42, 0.045, 'rust'), (9.43, -0.42, 0.045, 'rust'), (6.38, -1.45, 0.050, 'rust'), (8.62, 0.70, 0.10, 'groent'))): D.patch(fk, x, y, r, kd, 0.50 if kd != 'groent' else 0.25, K_, 80 + i, 1.5, 0.9)
    return D.done()


# ---------- under water: the bronze shoe, the rudder, the screw in its aperture, the bilge keels, the anodes ----------
RX_ = 1.02; PROP = (1.43, 0.0, 0.70); PR = 0.34                 # the rudder's stock, the propeller, its radius
def under(x, y):
    """the bottom's height at x and the half-breadth y"""
    z0 = zr(x); return next((z0 + 0.25 * k / 60 for k in range(300) if y_at(x, z0 + 0.25 * k / 60) >= abs(y)), z0)
def underwater(U):
    hi = Q == 2; pr, s = C['prop'], C['steel']; px, py, pz = PROP; up = V((0, 0, 1)); x0, x1 = RX_ - 0.11, X_KA + 0.24
    F.foil_rudder(U, (RX_, 0.0), 0.09, 1.3, 0.64, C['af'], thick=0.11, top=lambda x: zr(max(x, 0.0)) - 0.040, n=10 if hi else 4, rows=5 if hi else 1)
    if hi: rbox(U, x0, x1, -0.050, 0.050, -0.008, 0.052, pr, 0.010)
    else: abox(U, x0, x1, -0.050, 0.050, -0.008, 0.052, pr)
    F.propeller(U, PROP, (1, 0, 0), PR, pr, n=3, hub=0.20, pitch=0.80, skew=0.30, cpp=False, fine=hi)
    sweep(U, [(px + 0.09, 0, pz), (X_KA + 0.08, 0, pz)], 0.026, s, 12 if hi else 4)
    if not hi: return
    lathe(U, (RX_, 0, 0.048), up, [(0, 0.026), (0.045, 0.026)], pr, 12); sweep(U, [(RX_ - 0.045, 0, 0.085), (RX_ - 0.045, 0, zr(RX_) + 0.06)], 0.034, s, 12); lathe(U, (RX_ - 0.045, 0, zr(RX_) - 0.055), up, [(0, 0.060), (0.010, 0.068), (0.08, 0.068)], pr, 18)
    lathe(U, (X_KA + 0.06, 0, pz), (-1, 0, 0), [(0, 0.074), (0.06, 0.070), (0.098, 0.056), (0.105, 0.034)], pr, 20); lathe(U, (px + 0.22, 0, pz), (-1, 0, 0), [(0, 0.034), (0.010, 0.056), (0.062, 0.056), (0.072, 0.034)], C['anode'], 16)
    for sg in (1, -1):
        for x, z in ((2.60, 0.46), (3.10, 0.46)): F.anode(U, (x, sg * (wk(x) + 0.004), z), (0, sg, 0), (1, 0, 0), C['anode'], L=0.30, w=0.09, t=0.035, m_strap=s)
        F.anode(U, (RX_ - 0.26, sg * 0.036, 0.72), (0, sg, 0), (0, 0, 1), C['anode'], L=0.24, w=0.08, t=0.026, m_strap=s)
        # the bilge keel: a low fin along the turn of the bilge, that slows her roll (it lies in under the hull's own breadth)
        R = []
        for k in range(19):
            t = k / 18; x = lerp(3.0, 7.0, t); z = under(x, 1.38 - 0.26 * abs(2 * t - 1) ** 2); p, n = skin(x, z, sg); h = 0.105 * math.sin(math.pi * min(1.0, max(0.0, t * 0.96 + 0.02))) ** 0.35; w_ = V((1, 0, 0)).cross(n).normalized() * 0.009; R.append([p + w_ - n * 0.012, p + n * h + w_ * 0.6, p + n * h - w_ * 0.6, p - w_ - n * 0.012])
        for a, b in zip(R, R[1:]):
            for j in range(3): c = (a[j] + a[j + 1] + b[j] + b[j + 1]) / 4; m = (a[0] + a[3] + b[0] + b[3]) / 4; hm = (a[1] + a[2] + b[1] + b[2]) / 4; U.poly([a[j], b[j], b[j + 1], a[j + 1]], C['af'], (hm - m) if j == 1 else c - (m + hm) / 2)
        for e, o in ((R[0], -1), (R[-1], 1)): U.poly(e, C['af'], (o, 0, 0))
    zt = under(4.4, -0.45); lathe(U, (4.4, -0.45, zt + 0.02), (0, 0, -1), [(0, 0.070), (0.046, 0.070), (0.058, 0.056)], C['dark'], 20)                         # the sounder's transducer
    zi = under(3.7, 0.40); obb(U, (3.7, 0.40, zi), (0.10, 0, 0), (0, 0.078, 0), (0, 0.004, 0.014), pr, 0.004); [obox(U, (3.7, 0.40 + 0.028 * k, zi - 0.0142), (0.078, 0, 0), (0, 0.006, 0), (0, 0, 0.0008), C['black']) for k in range(-2, 3)]     # the water intake's grille


# ---------- the whole boat ----------
def build(fine=True):
    """the solids and the glass: 2 (or True) near, 1 the middle version, 0 (or False) far"""
    global Q
    Q = 2 if fine is True else int(fine); hi = Q == 2; M = Mesh('hull'); hull_shell(M); paint_lines(M, (Z_AF, Z_BT), (C['af'], C['boot'], C['hull']), SLB, XM)
    nose_paint(M)
    if hi: under_plates(M)
    hull = M.done(30, True)
    if hi:
        from mathutils.bvhtree import BVHTree
        SKIN[0] = BVHTree.FromPolygons([v.co.copy() for v in hull.data.vertices], [list(p.vertices) for p in hull.data.polygons]); cut_holes(hull, cutters())
    tint_paint(hull, wear); A = Sheet('fit', wear); G = Sheet('glass', wear)
    for part in (rubber, hull_fittings, deck_fittings, side_lights, mast, on_roof, mizzen, underwater): part(A)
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
    """where the name and the home port are written: across the round stern on the hull's paint under the fender, from port to starboard as it is
    read from astern (no name on the bows, Jonas 04.11.2026; the game finds the same place itself, vessel3d.js transom)"""
    ys = [STERN[0] * (1 - 2 * k / 12) for k in range(13)]; rows = []
    for u in (STERN[1], STERN[2]):
        z = zs(0.0) - u; rows.append([G(*skin(max(0.004, stern_x(y, z)) if abs(y) > 0.02 else 0.0, z, 1 if y >= 0 else -1, 0.006)[0]) for y in ys])
    return [rows]

NAME_W = 0.66                # the name on the brim over the front windows: half its strip's width
def name_house(G, off=0.010):
    """the boat's name on the brim's face over the front windows, following its curve, as the fishermen paint it (Jonas 11.11.2026 of the
    breisjark: «Navnet på båten skal bare være over styrhusvinduet på bremen og på akterspeilet»): [bottom row, top row] from starboard,
    the reader stands ahead (vessel3d.js houseFront)"""
    _, _, _, zr_ = wh_z(); top = [(x + lean(x, zr_), y) for x, y in PLAN]; lo, hi = (BRIM_O - 0.004, zr_ + 0.005), (BRIM_O * 0.32, zr_ + BRIM_H - 0.030)
    def row(t):
        P = round_plan(offset_poly(top, lerp(lo[0], hi[0], t)), [max(0.02, r + lerp(lo[0], hi[0], t)) for r in BRIM_R], 5); z = lerp(lo[1], hi[1], t)
        at = lambda y: max(lerp(a[0], b[0], (y - a[1]) / (b[1] - a[1])) for a, b in zip(P, P[1:] + P[:1]) if min(a[1], b[1]) <= y <= max(a[1], b[1]) and abs(a[1] - b[1]) > 1e-9)
        return [G(at(y) + off, y, z) for y in (NAME_W * (2 * k / 12 - 1) for k in range(13))]
    return [row(0.07), row(0.93)]

HX = 4.50                    # the hauler's station on the starboard waist
# (steg 125d, Jonas 15.11.2026, docs/planer/dekk/forslag.json: the starboard rail aft of the hauler is the work's, the tub, the bench and the
# hatch beside them; the net tub and the line tubs to port abreast of the hatch, carried aft when the gear is set)
GARN = (3.60, 1.30)          # the net tub's middle (1.00 x 1.20 m, along her)
STAMP0 = (3.15, 1.04)        # the aft inboard line tub: two across and three along from it (turned round, ry pi: the rows go forward and outboard)
TABLE = (1.80, -1.45)        # the game's gutting bench at the starboard bulwark aft of the bleeding tub
TUB = (3.20, -1.20)          # the bleeding tub, a step aft of the hauler
GUT_AT = (2.00, -0.90)       # the one who guts, inboard of the bench, facing out, the hatch behind him
BUOY = (6.32, 2.60)          # the second ring buoy on the house's port side abaft the window: x, the bracket's height over the sea
RAFT = (6.24, 0.70)          # the liferaft in its cradle on the roof to port of the mast
def kit_places(G):
    """the places where the game sets the deck kit (nothing that can be bought is modelled in, only its place, 19.10.2026): the liferaft on the
    wheelhouse's roof to port of the mast; the ring buoys, the first on the after wall to starboard with its bracket a hand and a half under
    the window's sill (Jonas 10.11.2026: «slik at den ikke dekker vinduet på bakveggen»), the second on the house's port side; the radome and
    the open array on the mast's bracket; the net tub and the line tubs to port abreast of the hatch; the freight on the hatch's lid and
    aft; the setter and the chute on the stern's cap beside the setting port, clear of the ladder"""
    r = lambda a: round(a, 3); h = cap(0.0) - zs(0.0); rad = G(RADX, 0.0, Z_RAD - 0.012)
    return {'raft': [G(RAFT[0], RAFT[1], crown(*RAFT) + 0.05) + [r(math.pi / 2)]],
            'buoys': [G(WX0 - 0.03, -0.62, WLE + Z_SILL - 0.35) + [0.0], G(BUOY[0], WY + 0.03, WLE + BUOY[1]) + [r(-math.pi / 2)]],
            'radar': rad, 'radarA': rad, 'setter': [-0.10, r(cap(0.0) - WLE), r(XM - top0(0.0, h).x), 0, 1],
            'garn': {'at': G(GARN[0], GARN[1], ddeck(*GARN)), 'ry': 0.0},
            'stamps': {'at': G(STAMP0[0], STAMP0[1], ddeck(*STAMP0)), 'ry': r(math.pi), 'n': 6},
            'cargo': [G(HC, 0.0, z_deck(HC) + HATCH_H) + [r(math.pi / 2)], G(0.72, 0.36, ddeck(0.72, 0.36) + 0.01) + [0.0]]}

def bower(G): return {'kind': 'plog', 'kg': 16, 'fair': G(XF + RLX, 0, cap(XF - 0.02) + 0.020 + 0.045), 'gypsy': G(WIND + 0.02, -0.129, rdeck(WIND, 0) + 0.215), 'side': 0, 'deck': False}

HP, FOV = -0.26, 60          # the bridge view's pitch (rad) and field: the dash inside it (check())
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; r = lambda a: round(a, 3); D = lambda x, y, o=0.0: G(x, y, ddeck(x, y) + o)
    z0, zs_, zh_, zr_ = wh_z(); f = cap_at(POLE, 1, 0.052); sl = lamp_z(); yd = (DOOR[0] + DOOR[1]) / 2; zd0 = ddeck(WX0, yd); ys = 1.57
    return {'bower': bower(G), 'eye': G(SKIP[0], SKIP[1], z0 + 1.65), 'skipperAt': G(SKIP[0], SKIP[1], z0), 'hp': HP, 'fov': FOV, 'runs': 1,
            # the hands: the fisher at the hauler on the starboard waist, the one who guts at the bench, one by the bleeding tub, one aft of the hatch
            'crewSpots': [D(4.40, -1.30) + [1.57], D(*GUT_AT) + [1.57], D(3.85, -0.95) + [3.14], D(2.15, 0.05) + [0.0]],
            # typed lights (B8): under 12 m an all-round white on the topmast and the side lights, the stern light on the flagstaff; the fishing
            # lights red over white on their arms (rule 26; the game lights them when she fishes); the deck lights forward and aft
            'lights': [[G(MX, 0, white_z()), [1, 0.95, 0.85], 'allround'], [G(LAMP_X + 0.012, WY + 0.068, sl), [1, 0.12, 0.1], 'port'], [G(LAMP_X + 0.012, -(WY + 0.068), sl), [0.1, 1, 0.35], 'stbd'],
                       [G(f.x - 0.105, f.y, f.z + 1.212), [1, 0.95, 0.85], 'stern'], [G(MX + FARM, 0, FISH[1]), [1, 0.12, 0.1], 'fishR'], [G(MX + FARM, 0, FISH[0]), [1, 0.95, 0.85], 'fishW'],
                       [G(WX1 + LEAN + 0.09, 0.0, zr_ - 0.115), [1, 0.95, 0.85], 'work'], [G(WX0 - 0.24, -0.86, zr_ - 0.105), [1, 0.95, 0.85], 'work']],
            'doors': [{'at': G(WX0 - 0.03, yd, zd0), 'w': r(DOOR[1] - DOOR[0]), 'h': r(WLE + DOOR[3] - zd0), 'in': G(WX0 + 0.62, yd, z0), 'to': 'helm', 'hinge': 'port'},
                      {'at': G(WX1 - 0.09, 0.34, z0), 'w': 0.62, 'h': 1.10, 'in': G(WX1 + 0.8, 0.34, z0 - 0.35), 'to': 'cabin', 'hinge': 'port'}],
            # the step in over the door's sill, and the moulded steps up to the foredeck on both sides of the house (the map's own link takes
            # neither within the width there is)
            'stairs': [{'from': D(WX0 - 0.32, yd), 'to': G(WX0 + 0.55, yd, z0)}] + [{'from': D(5.44, sg * ys), 'to': G(6.44, sg * ys, rdeck(6.44, ys))} for sg in (1, -1)],
            'names': name_strips(G), 'nameHouse': name_house(G), 'brim': 'hull', 'marks': letters(G, Tops, MARKS, 0.0200, 48),
            'scr': {'plot': [G(*p) for p in plot_face(0.0186)], 'vhf': [G(*p) for p in vhf_face(0.0774)]},
            'ladder': {'low': r(-0.36), 'top': r(cap(0.0) + 0.30 - WLE)},
            # the work at sea along the starboard rail in its order: the hauler (he bleeds the fish himself and throws it in the tub, solo), the
            # tub, the bench with the one who guts, the open hatch behind him: the fish are iced in the hold (nopack)
            'work': {'table': D(*TABLE), 'tub': D(*TUB), 'gut': D(*GUT_AT) + [1.571], 'solo': True, 'nopack': True},
            # the jigging places on the rails, in the order the machines are bolted on (F21): [side, z, x, y] on the cap itself
            'jigZ': [[sd, r(XM - x), r(sd * gunwale_y(x, -sd)), r(cap(x, -sd) - WLE)] for sd, x in JIG],
            'hatchSize': [r(v) for v in (HOLD[3] - HOLD[2], HOLD[1] - HOLD[0])],
            'hatch': G(HC, 0.0, z_deck(HC) + HATCH_H), 'bunk': G(8.6, 0.55, rdeck(8.6, 0) - 0.62), 'exhaust': G(*STACK),
            'deck': {'y': r(z_deck(3.0) - WLE), 'z': r(-(3.0 - XM))}, 'gw': r(cap(HX, -1) - WLE),
            'stern': r(XM - XA), 'bow': r(-(XF - XM)), 'side': 1.9, 'beam': BEAM, 'pl': 4.2, 'rl': 1.56, 'open': False, 'hand': False,
            'pole': G(f.x - 0.083, f.y, f.z + 1.16), 'hauler': G(HX, -(gunwale_y(HX) - 0.02), cap(HX, -1) + 0.24), 'filler': G(FIL, ybw(FIL) - 0.14, ddeck(FIL, 1.6) + 0.06),
            'kit': dict(kit_places(G), **potplaces.kit('havsjark35'))}


# ---------- the checks against the tables, the data and the rules ----------
def displacement(wl):
    xs = [XA + (XF - XA) * i / 400 for i in range(401)]
    def area(x):
        s = [(y, z) for y, z, _, _ in section(x, False)]; a = 0.0
        for (y0, z0), (y1, z1) in zip(s, s[1:]):
            za, zb = min(z0, wl), min(z1, wl)
            if z1 > z0 and za < wl: a += (y0 + y1) / 2 * (zb - za)
        return 2 * a
    A = [area(x) for x in xs]; return sum((A[i] + A[i + 1]) / 2 * (xs[i + 1] - xs[i]) for i in range(400)) * 1.025, max(A)

def check():
    global Q
    Q = 2; out = []; D_ = lambda t, ok: out.append((t, ok)); ve, _ = displacement(WLE); v, amax = displacement(WL); h0 = cap(0.0) - zs(0.0)
    D_('den tomme båten (spillets vannlinje, %.2f m over kjølen): %.2f t mot %.1f t i VESSELS (valg 18 A: disp er den tomme båten); lastet til %.2f m: %.2f t (%.1f t om bord), største snitt %.2f m2' % (WLE, ve, DISP, WL, v, v - ve, amax), abs(ve - DISP) / DISP < 0.05)
    xs = [XA + (XF - XA) * i / 400 for i in range(401)]; loa = XF - XA; D_('lengde over alt %.2f m (hekken til stevnens topp; baugrulla til %.2f) mot %.2f' % (loa, XF + RLX + 0.08, L), abs(loa - L) / L < 0.01)
    mb = max(hbs(x) for x in xs[::4]); D_('største bredde %.2f m (fenderlista %.2f) mot %.2f; vannlinja %.2f m, %.0f %%' % (2 * mb, 2 * mb + 0.074, BEAM, 2 * max(hbw(x) for x in xs), 100 * max(hbw(x) for x in xs) / mb), abs(2 * mb + 0.074 - BEAM) / BEAM < 0.03)
    dr = WL - min(kb(x) for x in xs if x >= X_KA); D_('dypgang %.2f m med kjølen lastet, %.2f tom (skoen 0,008 under) mot %.2f' % (dr, dr - WL + WLE, DRAFT), abs(dr - DRAFT) < 0.02)
    D_('skroget %.2f m over vannet midtskips ved fenderlista, %.2f ved stevnen, %.2f ved hekken; dekket %.2f over vannet midtskips lastet' % (zs(XM) - WL, zs(XF) - WL, zs(XA) - WL, z_deck(XM) - WL), z_deck(XM) - WL > 0.3)
    D_('skansen %.2f m over arbeidsdekket ved luka, %.2f i midja der det hales, %.2f ved hekken' % (cap(3.2) - z_deck(3.2), cap(HX, -1) - z_deck(HX), cap(0.3) - z_deck(0.3)), cap(3.2) - z_deck(3.2) > 0.85 and 0.6 < cap(HX, -1) - z_deck(HX) < 0.75)
    wz, lz = white_z(), lamp_z(); D_('den hvite rundtlysende %.2f m over sidelanternene (vedlegg I 2(d): minst 1 m)' % (wz - lz), wz - lz >= 1.0)
    hs, hw = lz - cap(LAMP_X), wz - cap(MX); D_('sidelanternene %.2f m over skroget, den hvite %.2f (vedlegg I 2(g): sidene høyst tre firedeler så høyt, %.2f)' % (hs, hw, 0.75 * hw), hs <= 0.75 * hw)
    sp = FISH[1] - FISH[0]; D_('fiskelysene rødt over hvitt %.2f m fra hverandre (vedlegg I 2(i), under 20 m: minst 1 m), det hvite %.2f m over sidelanternene (2(j): minst to ganger avstanden, %.2f)' % (sp, FISH[0] - lz, 2 * sp), sp >= 1.0 and FISH[0] - lz >= 2 * sp)
    f = cap_at(POLE, 1, 0.052); mt = math.hypot(MX - f.x, f.y); D_('masta med den hvite står %.1f m fra flaggstanga og over den: spillet gir vimpel (båten har mast)' % mt, mt > 1.0 and wz > f.z + 1.3); D_('høyden over vannet %.2f m mot %.2f i VESSELS' % (wz + 0.07 - WLE, 8.61), abs(wz + 0.07 - WLE - 8.61) < 0.10)
    tip = PROP[2] + PR; low = PROP[2] - PR
    D_('propellen Ø %.2f: %.2f m klaring til skroget over, %.2f til skoen under, %.2f til kjølen forut, %.2f til roret akter' % (2 * PR, zr(PROP[0]) - tip, low - 0.052, X_KA - PROP[0] - 0.09, PROP[0] - 0.09 - RX_), zr(PROP[0]) - tip > 0.08 and low - 0.052 > 0.05 and X_KA - PROP[0] - 0.09 > 0.1 and PROP[0] - 0.09 - RX_ > 0.1)
    z0, zs_, zh_, zr_ = wh_z(); ey = z0 + 1.65; D_('styrehuset: %.2f m under taket over dørken der skipperen står (brotest: 1.8 for den som står)' % (zr_ - z0), zr_ - z0 >= 1.8)
    D_('frontrutenes karm %.2f m over fordekket foran dem' % (zs_ - rdeck(WX1 + 0.05, 0)), zs_ - rdeck(WX1 + 0.05, 0) > 0.05); D_('øyet %.2f m over vinduskarmen, %.2f under vinduets overkant' % (ey - zs_, zh_ - ey), ey - zs_ > 0.2 and zh_ - ey > 0.05)
    c = sum(plot_face(0.02), V((0, 0, 0))) / 4; ang = math.degrees(math.atan2(ey - c.z, math.hypot(c.x - SKIP[0], c.y - SKIP[1]))); D_('kartplotteren %.0f grader under øyet (hp %.2f rad og fov %d: synsfeltet går ned til %.0f grader)' % (ang, HP, FOV, math.degrees(-HP) + FOV / 2), ang <= math.degrees(-HP) + FOV / 2)
    dw = wheel_c().x - SKIP[0]; D_('rattet %.2f m forut for øyet (skipperen står bak det, ikke i det)' % dw, 0.3 <= dw <= 0.55)
    # (the game's deck map, vessel3d.js deckMap: a floor needs 1.85 m free over it; a surface within 0.6 m and 1.6 m of a part one can step onto is joined to the deck)
    head = zr_ - 0.03 - ddeck(WX0, 0); D_('taket henger %.2f m akter for akterveggen med %.2f m fri høyde over dekket (dekkskartet: 1.85)' % (OVER + BRIM_O, head), head >= 1.85)
    side = capline(6.6, 1)[0].y - FE[1][1] - (WY + BRIM_O); rh = zr_ - 0.03 - rdeck(6.6, 1.6); D_('gangen ved siden av styrhuset %.2f m bred utenfor bremmen, %.2f m innenfor kanten ved veggen; bremmens underslag %.2f m over den' % (side, capline(6.6, 1)[0].y - WY, rh), side >= 0.30)
    D_('redskapstårnets topp %.2f m over dekket (knyttes ikke til dekket over 1,6 m), armens underside %.2f m over dekket ved enden' % (Z_TW - z_deck(1.9), Z_TW - 0.015 - 0.115 - 0.12 - ddeck(ARM[0], ARM[1])), Z_TW - z_deck(1.9) > 1.6 and Z_TW - 0.25 - ddeck(ARM[0], ARM[1]) >= 1.85)
    gz = cap(HX, -1) + 0.10; rt_ = WLE + SPORT[2] + 0.080; D_('setteporten i hekken: rullens topp %.2f m, redskapet går ut i %.2f m (spillets midjehøyde + 0,10), skansens topp ellers %.2f; porten y %.2f til %.2f rundt %.2f' % (rt_, gz, cap(0.0), SPORT[0], SPORT[1], -0.45), rt_ < gz - 0.02 and SPORT[0] + 0.1 < -0.45 < SPORT[1] - 0.1)
    tubs = [(STAMP0[0] + 0.5 * k, STAMP0[1] + 0.52 * j) for k in range(3) for j in range(2)]; wst = min(min(x - 0.25 for x, _ in tubs), GARN[0] - 0.5) - TWR[1]; D_('stampene og binga står %.2f m klar av redskapstårnet, %.2f m klar av luka' % (wst, min(min(y for _, y in tubs) - 0.25, GARN[1] - 0.6) - HOLD[3]), wst > 0.1)
    zh = Z_PL - 0.0; h = V((BOOM[0], 0, BOOM[1])); D_('lossebommens hode %.2f m aktenfor masta, over luka (%.2f til %.2f), %.2f m over dekket; kroken henger %.2f m over dekket' % (MX - BOOM[0], HOLD[0], HOLD[1], h.z - z_deck(BOOM[0]), 3.42 + WLE - 0.10 - z_deck(BOOM[0])), HOLD[0] < BOOM[0] < HOLD[1] and 3.32 + WLE - z_deck(BOOM[0]) > 2.1)
    lo = 0.36; D_('leiderens nederste trinn %.2f m under vannlinja (FOR-2013-11-22-1404 § 63: minst 0,30)' % lo, lo >= 0.30)
    m4 = lambda R: (R[1] - R[0]) / (R[3] - R[2]); lad = LAD - LAD_W - 0.0175 - STERN[0]; lipp = min(cap(x) - (zs(x) + 1 - MARKS[2]) for x in MARKS[:2])
    D_('merket %.0f cm høye bokstaver (§ 23: 15), stripa %.2f ganger så lang som den er høy, plata %.3f m under kanten; leideren %.3f m utenfor navnet på hekken' % (74 * (MARKS[3] - MARKS[2]), m4(MARKS), lipp, lad), 74 * (MARKS[3] - MARKS[2]) > 15 and abs(m4(MARKS) - 4) < 0.1 and lad > 0.01 and lipp > 0.02)
    # vessel3d: the hull from 0.3 m under the water to 1.5 m over it, with what stands out over the side
    z0b, z1b = WLE - 0.3, WLE + 1.5; fw = max([x for x in xs if zr(x) < z1b and y_at(x, min(zs(x), z1b)) > 0]); ln = fw + 0.02 - (min(stern_x(0, zs(0.0)), 0.0) - 0.04 - 0.06); D_('vessel3d: skroget i båndet -0,3 til 1,5 m er %.2f m langt (lengden %.2f, -6 %% til +3 %%) og %.2f m bredt (bredden %.2f, ±5 %%)' % (ln, L, 2 * mb + 0.074, BEAM), -0.06 < (ln - L) / L < 0.03 and abs(2 * mb + 0.074 - BEAM) / BEAM < 0.05)
    # the hull's fairness (sulebas-bygging kap. 16; Jonas 01.11.2026: «Baugen ser veldig bulkete ut»): the waterlines' slope from one 6 cm step to the next
    worst = (0.0, 0, 0)
    for z in (0.5, 0.8, 1.0, 1.3, 1.6, 1.9, 2.2, 2.5):
        X = [3.0 + 0.06 * i for i in range(125) if zr(3.0 + 0.06 * i + 0.18) < z - 0.05 and stem_x(z) > 3.0 + 0.06 * i + 0.25]; yv = [y_at(x, min(z, zs(x))) for x in X]; d = [b - a for a, b in zip(yv, yv[1:])]
        for i in range(1, len(d)): worst = max(worst, (abs(d[i] - d[i - 1]), X[i], z))
    D_('vannlinjene jevne: største endring i stigningen %.4f m per 6 cm-steg (ved x %.2f, z %.1f; en bule synes over rundt 0,02)' % worst, worst[0] < 0.02)
    for t, ok_ in out: print(('OK   ' if ok_ else 'FEIL ') + t)
    return all(o for _, o in out)


SHOTS = [('bow3q', (17.5, -10.5, 4.2), (5.3, 0, 2.7), 35), ('stern3q', (-8.0, 10.0, 4.8), (4.6, 0, 2.7), 33), ('side', (5.2, 21, 3.0), (5.2, 0, 3.6), 32),
         ('above', (12.5, -9.0, 12.0), (5.0, 0, 2.2), 35), ('deck', (0.0, -4.2, 5.6), (4.8, 0.3, 2.2), 30)]
EYE = (SKIP[0], SKIP[1], z_wh() + 1.65)
ZC = z_deck(3.0)             # the working deck's height (for shots.py K5)
CLOSE = [('c_helm', (6.2, -0.10, 4.1), (7.45, -0.5, 3.3), 24, False, False), ('c_wh', (0.6, -3.2, 4.4), (5.6, 0.0, 3.5), 30, True, False),
         ('c_stern', (-3.0, -2.2, 3.2), (0.2, 0, 2.4), 32, True, False), ('c_bow', (12.4, -2.0, 4.4), (9.9, 0, 3.3), 30, False, False),
         ('c_aperture', (1.4, -3.4, 0.6), (1.35, 0, 0.65), 30, False, False), ('c_work', (3.2, -0.4, 6.0), (3.2, 0.1, 2.2), 28, False, False)]

def main():
    os.makedirs(OUT, exist_ok=True)
    if 'check' in sys.argv: sys.exit(0 if check() else 1)
    check(); reset(); colours(); solids, glass = build(True); join(solids, 'BOAT0'); join(glass, 'GLASS0')
    if 'fast' not in sys.argv and 'dry' not in sys.argv: beauty(OUT, 'hj', WL, SHOTS)
    # the riding sail's two parts (the game draws the one the state asks for: set at sea, furled in port)
    sS, sF = sail_set(True), sail_furled(True); sS.name = 'SAIL'; sF.name = 'SAILF'
    for o in (sS, sF): o.hide_render = True
    ex = {'frame': 'kystfiske: x starboard, y up from the waterline, z aft; metres', 'type': 'sjark', 'name': 'Havsjark 35 fot', 'len': L, 'beam': BEAM, 'draft': DRAFT, 'anchors': anchors()}
    from havkit import calm_shade
    export_boat(build, to_game, to_game_n, OUT, 'havsjark35.glb', os.path.join(ROOT, 'src', 'data', 'boat-havsjark35.b64'), ex,
                side=(os.path.join(ROOT, 'src', 'data', 'boat-havsjark35-side.b64'), 4.8, 3.6, 12.8), dry='dry' in sys.argv, mid=middle, samples=128,
                shade_fix=lambda o: (calm_shade(o, big=0.20, side=0.05, off=0.06), even_shade(o)),
                more=[{'name': 'sail', 'obj': sS, 'ao': False, 'show': False}, {'name': 'sailf', 'obj': sF, 'ao': False, 'show': False}])


if __name__ == '__main__':
    main()
