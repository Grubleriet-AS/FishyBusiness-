"""Plastsjarken: a 31 ft Norwegian GRP coastal boat of the eighties, moulded round-sterned, the way the working boats of the type look today:
a full-length keel, a black rubber fender along the joint between hull and deck, a painted band over it, a white moulded bulwark right round
the boat, a raised foredeck with a tube rail, and a low wheelhouse forward with the working deck aft (steg 302, 28.12.2026; the third model).

Built after photographs of four boats of the type (docs/skipsmodeller/plastsjark-grunnlag.md kap. 11 has the sources and the list of what the
second model lacked; no photograph is in the repository) and the published measures: length over all 9.26-9.45 m, beam 3.05-3.30 m, draft
1.2-1.5 m, 5-6 t as a working boat, 68-200 hp. The game's boat (VESSELS.plastsjark): 9.45 x 3.30 m, 1.35 m draft with the keel, 6 t.
The lines under the water, the waterlines, the wheelhouse's place (Jonas 09.11.2026: «Forut»), its sunk sole, the brim whose lower edge
stands out (Jonas) and every place the game works at are the second model's.

The hull is ONE surface: both sides round the stern with the keel, the bulwark's cap and inside, the working deck, the step up and the
raised side decks and foredeck share their points (Mesh). Openings are real holes: the freeing slots, the portholes, the outlets. The parts
under it come from hullkit.py, fittings.py, skitt.py and sjarkkit.py (the lines, the rails, the instruments).

Paint: 1 the hull under the fender, 2 the band over it and the wheelhouse's brim, 3 the white: the bulwark, the decks' edges and the house,
4 the non-slip decks. The registration mark stands white on a black plate of its own, so it reads whatever she is painted.

Nothing that can be bought is modelled in (the game sets the deck kit at the places in kit, 19.10.2026): no hauler, no tubs, no liferaft, no
radar, no ring buoys, no net clearer. The plotter and the VHF are standard on this boat (VESSELS.plastsjark.std) and are part of her.

    pip install bpy==4.5.4   (Python 3.11)
    python3.11 tools/boats/plast31.py            -> src/data/boat-plast31.b64 (+ the side picture), renders in tools/boats/out/
    python3.11 tools/boats/plast31.py fast       -> the same without the renders
    python3.11 tools/boats/plast31.py fast dry   -> no renders, the GLB only in tools/boats/out
    python3.11 tools/boats/plast31.py check      -> the checks against the tables, the data and the rules only

Frame: x forward from the stern's top, y to port, z up from the keel's underside (the base line); the waterline is z = 1.35."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from bpyutil import *
import bpyutil
import fittings as F
import potplaces   # the stacks of conical pots (OB16, tools/boats/potplaces.json; the plastsjark has none, OB7: «Ingen teiner»)
from hullkit import *
from skitt import Skitt
from sjarkkit import *

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'out')
Q = 2                        # the detail: 2 near (lod0), 1 the middle one (lodm), 0 far (lod1)
L = 9.45; BEAM = 3.30; DRAFT = 1.35; DISP = 6.0               # VESSELS.plastsjark
WL = 1.35; XA = 0.0; XF = 9.45; XM = (XA + XF) / 2; HB = BEAM / 2
WLE = WL - 0.03              # the empty boat's waterline: the game's water plane (y = 0); the loaded one is WL
X_KA = 1.30                  # the keel's after edge, the forward side of the propeller's aperture
SLB = 0.012                  # the paint lines rise 12 mm a metre forward of midships
Z_AF = WL + 0.04; Z_BT = WL + 0.13                           # the antifouling to 4 cm over the water, the boot top over it


# ---------- the lines (metres): the second model's tables (published measures, check(): 6.0 t), but for the stern, which is round and full
# to the sheer now, in one with the sides, as on every photograph ----------
SHEER = [(XA, 2.50), (1.5, 2.44), (3.2, 2.41), (5.0, 2.46), (6.5, 2.58), (7.8, 2.76), (8.8, 2.93), (XF, 3.04)]
BS = [(XA, 1.50), (1.0, 1.585), (3.0, 1.65), (5.0, 1.65), (6.5, 1.56), (7.5, 1.36), (8.3, 1.02), (8.9, 0.60), (9.25, 0.25), (XF, 0.0)]
BW = [(XA, 1.16), (1.0, 1.28), (3.0, 1.40), (5.0, 1.38), (6.3, 1.21), (7.3, 0.92), (8.0, 0.58), (8.4, 0.29), (8.715, 0.05), (XF, -0.55)]   # (on through the stem at the same slope: flattened out there, the waterline ended hollow and the bow got a crease)
KEEL = [(X_KA, 0.03), (1.6, 0.0), (3.5, 0.0), (5.2, 0.07), (6.3, 0.20), (7.1, 0.38), (7.7, 0.60), (8.1, 0.79), (8.5, 1.07), (8.68, 1.27), (8.80, 1.50),
        (8.975, 1.90), (9.155, 2.31), (9.32, 2.68), (XF, 3.032)]
ZROOT = [(XA, 1.28), (0.5, 1.16), (1.0, 1.04), (1.6, 0.93), (2.4, 0.86), (3.6, 0.82), (4.8, 0.84), (5.8, 0.89), (6.6, 0.96), (7.3, 1.05)]
WKB = [(X_KA, 0.0), (X_KA + 0.16, 0.075), (3.0, 0.080), (6.0, 0.070), (7.6, 0.052), (XF, 0.040)]   # the keel's (the stem's) half siding
XR = 1.25                    # the stern rounds in from here
H = Lines(SHEER, BS, BW, KEEL, ZROOT, WKB, WL, XR, 3.2, 0.12, (0.28, 0.46, 0.34), flare=(6.0, 8.5, 0.26))
_y0 = H.y_at
def y_at(x, z):
    """the outside's half-breadth, the stem rounded in plan: the last centimetres to the stem's fore edge drawn round (radius 5-6 cm), as a
    moulding is, where the tables run to a point at the sheer and to the keel's flat siding lower down"""
    y = _y0(x, z)
    if x < 7.3: return y
    d = H.stem_x(z) - x
    if d <= 0: return 0.0 if x > 8.0 else y
    w = wk(x) * 0.85; r = 0.048; r2 = y * y - (w * max(0.0, 1 - d / 0.08)) ** 2 + 2 * r * d * max(0.0, 1 - d / 0.26) ** 2
    return lerp(y, math.sqrt(max(0.0, r2)), ss(7.4, 8.3, x))
H.y_at = y_at
zs, hbs, hbw, kb, wk, zr, x_of, stem_x, nrm, skin, stern_x = H.zs, H.hbs, H.hbw, H.kb, H.wk, H.zr, H.x_of, H.stem_x, H.nrm, H.skin, H.stern_x


# ---------- the mouldings of the outside (under the sheer) ----------
BW_H = 0.55                  # the bulwark: the working deck lies this far under the sheer
FEND = (0.625, 0.560)        # the black rubber fender along the joint between hull and deck: from, to; 3.4 cm out
BAND = (0.575, 0.425)        # the painted band over it: from, to amidships, standing 8 mm out of the bulwark; it narrows to the stem (band_top)
BT = [(XA, 0.405), (3.5, 0.415), (6.5, 0.452), (XF, 0.512)]
CAP = 0.085                  # the bulwark's cap, its width; its edge rolled
TOE = 0.10                   # the raised deck lies this far under the sheer: the cap is its toe rail
X_ST0, X_ST1 = 4.72, 5.05    # the moulded step from the working deck up to the raised side deck: its foot, its head
KN = [(XA, 1.52), (2.0, 1.565), (3.0, 1.605), (4.5, 1.70), (6.5, 1.88), (8.0, 2.07), (XF, 2.30)]     # the moulded knuckle in the topsides, from the stem falling aft
KN_O = 0.018                 # how far the side over it stands out of the side under it
def z_deck(x): return zs(x) - BW_H
def z_kn(x): return interp(KN, x)
def band_top(x): return interp(BT, x)
def kn_fade(x): return ss(1.7, 3.4, x) * ss(9.05, 8.6, x)
def off(x, z):
    """how far the moulded outside stands out of the lines: the topsides over the knuckle lap out over those under it and run back into
    the lines up to the fender; the band stands proud of the bulwark"""
    u = zs(min(max(x, XA), XF)) - z; zk = z_kn(x); o = 0.0
    if z > zk: o = KN_O * kn_fade(x) * max(0.0, 1 - (z - zk) / max(0.05, zs(x) - FEND[0] - 0.03 - zk))
    if band_top(x) - 0.0005 <= u <= BAND[0] + 0.001: o = 0.008
    return o * (ss(0.042, 0.17, stem_x(z) - x) if x > 8.6 else 1.0)
H.off = off
EDGE = [(0.040, 0.0), (0.022, -0.003), (0.008, -0.012), (0.0, -0.028)]      # the cap's rolled outer edge (under the sheer, out)
NB, NT = 14, 10              # rows over the bottom and over the topsides (near)
KH = (0.0035, 0.018, 0.050, 0.105)                                         # the nose's rows over the stem's fore edge
def section(x, fine=None):
    """the outside at x from the keel's underside at the centre line up to the cap's rolled edge: [(y, z, kind of the strip over it, how
    far out)], the same count at every station. k the keel and the stem's nose, b the body under the fender, n the band, w the white"""
    hi = Q == 2 if fine is None else fine; s = zs(x); z0 = zr(x); w0 = H.body(x)[0][0]; e = ss(7.4, 8.0, x); out = []
    if x >= X_KA - 1e-9: zk = kb(x); w = min(wk(x), w0) if w0 > 0 else wk(x)
    else: zk = z0; w = 0.0
    nk = 3 if hi else 1; out.append((0.0, zk, 'k', 0.0)); KZ = KH if hi else (0.02, 0.105); top = max(1e-4, s - zk - 0.042 if s - zk > 0.05 else (s - zk) * 0.16)
    kz = lambda k: zk + min(KZ[k], top * 0.999)
    for k in range(nk): t = k / nk; z = lerp(lerp(zk, z0, t), kz(k), e); out.append((lerp(lerp(w, w0, t), y_at(x, z), e), z, 'k', 0.0))
    zl = lerp(z0, kz(nk), e); zf = s - FEND[0]; zn = max(min(z_kn(x), zf - 0.04), z0 + 0.02 if e < 1 else zl); nb, nt = (NB, NT) if hi else (6, 3) if Q else (3, 1)
    A = H.arc_pts(x, zn, nb)
    for k in range(nb): z = lerp(A[k][1], lerp(zl, max(zl, zn), k / nb), e); out.append((max(A[k][0], w0 if k == 0 else 0.0) if e <= 0 else y_at(x, z), z, 'b', 0.0))
    P = [(zn, 'l')] + ([(zn + 0.004, 'b')] if hi else []) + [(lerp(zn, zf, k / nt), 'b' if k < nt else 'f') for k in range(1, nt + 1)]
    bt = band_top(x)
    if hi: P += [(s - d, k) for d, k in ((BAND[0] + 0.0012, 'n'), (BAND[0], 'n'), ((BAND[0] + bt) / 2, 'n'), (bt, 'n'), (bt - 0.004, 'w'), (0.34, 'w'), (0.255, 'w'), (0.17, 'w'), (0.085, 'w'))]
    else: P += [(s - BAND[0], 'n'), (s - bt, 'w')] + ([] if Q else [(s, 'e')])
    for i, (z, k) in enumerate(P):            # (forward, the rows under the stem's nose run together on its edge)
        o = 0.0 if i == 0 or (not hi and k != 'n') else off(x, z); lo = zl
        out.append((y_at(x, z), z, k, o) if (z > lo and not (i == 1 and hi and zn <= lo + 1e-6)) or e <= 0 else (y_at(x, lo), lo, k, 0.0))
    if hi or Q: out += [(y_at(x, max(zl, s - d)), max(zl, s - d), 'e', o) for d, o in (EDGE if hi else (EDGE[0], EDGE[3]))]
    return out


# ---------- colours: weathered white gelcoat, a signal-red band and brim, red non-slip decks, black antifouling (zones: 1 the hull, 2 the band
# and the brim, 3 the bulwark and the house, 4 the decks; 10j-paint.js) ----------
C = {}
def colours():
    w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, rgb, g, zone=z, metal=metal, emit=emit))
    w('af', (0.045, 0.047, 0.052), 0.10); w('boot', (0.040, 0.042, 0.047), 0.30); w('hull', (0.87, 0.875, 0.86), 0.50, 1); w('band', (0.62, 0.050, 0.045), 0.45, 2)
    w('white', (0.885, 0.885, 0.865), 0.42, 3); w('inner', (0.80, 0.78, 0.71), 0.25); w('deck', (0.44, 0.115, 0.095), 0.08, 4)
    w('steel', (0.70, 0.72, 0.74), 0.80, 0, 0.8); w('chrome', (0.84, 0.85, 0.87), 0.95, 0, 0.9); w('galv', (0.50, 0.52, 0.53), 0.40, 0, 0.5); w('alu', (0.63, 0.65, 0.67), 0.50, 0, 0.6); w('check', (0.58, 0.60, 0.62), 0.45, 0, 0.6)
    w('dark', (0.11, 0.12, 0.13), 0.25); w('black', (0.035, 0.035, 0.040), 0.4); w('rubber', (0.045, 0.046, 0.052), 0.20); w('frame', (0.07, 0.07, 0.08), 0.45); w('plate', (0.030, 0.031, 0.035), 0.30)
    w('screen', (0.03, 0.05, 0.07), 0.9); w('bezel', (0.15, 0.17, 0.21), 0.4); w('cush', (0.15, 0.15, 0.17), 0.35); w('switch', (0.20, 0.21, 0.22), 0.4); w('dial', (0.10, 0.105, 0.11), 0.3); w('mark', (0.90, 0.90, 0.86), 0.3); w('needle', (0.90, 0.35, 0.10), 0.4)
    w('wood', (0.40, 0.22, 0.12), 0.35); w('wheel', (0.36, 0.17, 0.075), 0.65); w('brass', (0.72, 0.58, 0.28), 0.8, 0, 0.9); w('teak', (0.46, 0.33, 0.21), 0.15); w('sole', (0.24, 0.24, 0.25), 0.15); w('panel', (0.42, 0.075, 0.065), 0.35)
    w('canvas', (0.10, 0.16, 0.26), 0.08); w('rope', (0.62, 0.60, 0.53), 0.1); w('green', (0.07, 0.34, 0.30), 0.12); w('orange', (0.80, 0.30, 0.08), 0.12); w('hose', (0.30, 0.40, 0.34), 0.35); w('buoy', (0.85, 0.32, 0.12), 0.35)
    w('prop', (0.62, 0.45, 0.22), 0.7, 0, 0.9); w('anode', (0.55, 0.56, 0.55), 0.2); w('iron', (0.20, 0.17, 0.155), 0.2); w('cabin', (0.05, 0.05, 0.06), 0.2); w('curtain', (0.34, 0.30, 0.27), 0.05); w('yellow', (0.70, 0.52, 0.08), 0.35); w('cream', (0.78, 0.71, 0.46), 0.45)
    w('lampR', (0.90, 0.10, 0.08), 0.8, 0, 0, 0.5); w('lampG', (0.10, 0.80, 0.25), 0.8, 0, 0, 0.5); w('lampW', (1.0, 0.97, 0.88), 0.8, 0, 0, 0.5); w('lens', (0.95, 0.94, 0.85), 0.9); w('red', (0.70, 0.05, 0.04), 0.6); w('board', (0.88, 0.88, 0.85), 0.35)
    C['glass'] = mat('glass', (0.07, 0.10, 0.13), 0.95)

def paint_line(x, z0):
    """a paint line's height at x: z0 amidships, rising SLB a metre forward (the plane build() cuts it with)"""
    return z0 + SLB * (x - XM)


# ---------- where the lettering is, and the openings ----------
# (strips four times as long as they are high, the letters three quarters of it: view3d/13-instruments.js markTex)
MARKS = (6.52, 7.44, 0.115, 0.345)     # the registration mark's black plate on each bow: x from, to; its top and foot under the sheer (17 cm letters, § 23)
CALLS = (5.62, 6.18, 0.185, 0.325)     # the call sign's place abaft it (10 cm letters): no plate, a boat under 10.67 m has none (06b-coastports.js callNeeded)
STERN = (0.62, 0.050, 0.330)           # the name and the home port on the white across the stern: half their width; top and foot under the sheer (vessel3d.js transom)
def lettered(x, up):
    """1 where lettering is on her side (x along, up under the sheer), fading out round it: clean there, the dirt kept off"""
    return max(ss(0.16, 0.03, max(a - x, x - b, 0.0)) * ss(0.05, 0.005, max(c - up, up - d, 0.0)) for a, b, c, d in (MARKS, CALLS))
SLOTS = (1.95, 3.05, 4.10); SLOT = (0.30, 0.460, 0.535)                # the working deck's freeing slots through the band, three a side: where; long, top and foot under the sheer (no flaps, Jonas)
PORTS = [(5.24, 0.24), (7.80, 0.235)]; PORT_R = 0.095                  # the portholes in the bulwark (the engine casing's room, the forecabin): x, under the sheer
EXH_W = (2.10, -1, 0.26); BILGE = (4.60, -1, 0.34)                     # the wet exhaust, the bilge pump's outlet (x, side, height over the water)
OUTS = [(4.60, -1, 0.34, 0.016), (5.60, -1, 0.40, 0.016), (5.95, 1, 0.42, 0.018), (3.30, 1, 0.36, 0.022)]     # and the sink's, the toilet's, the deck wash's: x, side, height, radius


# ---------- the wear, a corner at a time: gelcoat and paint of 1982, worked every day (what runs and stains is dirt()) ----------
def wear(p, m, n):
    x, y, z = p; nm = m.name; side = 1 if y > 0 else -1; xs_ = min(max(x, 0.0), XF)
    if nm == 'hull':
        up = zs(xs_) - z; cl = lettered(xs_, up); v = 0.985 + 0.040 * n3(x * 2.6, z * 5.0, side) + 0.02 * n3(x * 9.0, z * 2.0, side * 4.0)
        kn = 0.16 * ss(0.030, 0.002, abs(z - z_kn(xs_) + 0.006)) * kn_fade(xs_) * (1.0 if z < z_kn(xs_) + 0.002 else 0.2)                                          # the shade and the dirt under the knuckle
        grime = 0.15 * ss(0.20, 0.0, z - paint_line(x, Z_BT)) * (0.55 + 0.45 * ss(-0.3, 0.3, n3(x * 5.0, side * 2.0, 1.0)))
        scuff = 0.10 * ss(0.10, 0.6, n3(x * 6.0, z * 2.0, side * 3.3)) * ss(0.26, 0.0, abs(up - 0.80)); fend = 0.08 * ss(0.09, 0.0, up - FEND[0])                  # quays and fenders; the black that rubs off the rubber
        yl = 0.30 * ss(0.05, 0.65, n3(x * 1.2, z * 3.0, side * 7.1)) * (1 - 0.8 * cl); f = v * (1 - grime) * (1 - scuff) * (1 - kn) * (1 - fend); c = toward(m, (0.79, 0.76, 0.65), yl)
        return [c[0] * f, c[1] * f, c[2] * f * (1 - 0.06 * grime), (1 - 0.5 * grime) * (1 - 0.5 * scuff) * (1 - 0.7 * kn)]
    if nm == 'band':
        v = 0.95 + 0.20 * ss(0.0, 0.6, n3(x * 3.0, z * 7.0, y * 3.0)); g = 0.10 * ss(0.2, 0.7, n3(x * 8.0, z * 14.0, side * 2.0)); c = toward(m, (0.70, 0.22, 0.17), 0.30 * ss(0.0, 0.7, n3(x * 1.4, y * 1.4, z * 2.0)))        # the red gone pink where the sun gets at it
        return [q * v * (1 - g) for q in c] + [min(1.0, 0.9 + 0.1 * v) * (1 - 0.5 * g)]
    if nm in ('af', 'boot'):
        v = 0.90 + 0.30 * n3(x * 2.5, z * 6.0, y * 2.0); g = ss(WL - 0.14, WL + 0.02, z) * (0.35 + 0.65 * ss(-0.3, 0.4, n3(x * 3.0, side * 1.3, 4.1)))         # slime and weed at the water
        return [v * (1 + 0.9 * g), v * (1 + 1.5 * g), v * (1 + 0.35 * g)]
    if nm == 'white':
        s = zs(xs_); v = 0.98 + 0.05 * n3(x * 4.0, y * 4.0, z * 4.0); lo = 0.0; inn = abs(y) < y_at(min(xs_, XF - 0.05), min(z, s)) - 0.035 if x < X_ST1 and z < s - 0.03 else False
        if inn: lo = 0.16 * ss(0.30, 0.0, z - z_deck(xs_)) + 0.12 * ss(0.05, 0.55, n3(x * 7.0, y * 2.0, z * 5.0)) + 0.05                                        # the bulwark's inside worked against: slime, scuffs
        elif n.z > 0.6 and x < X_ST1 and z < s + 0.05: lo = 0.10 * ss(0.05, 0.5, n3(x * 7.0, y * 7.0, 2.0)) + 0.16 * ss(0.8, 0.2, abs(x - 2.05)) * (1.0 if side < 0 else 0.4)   # the cap: the line and the boxes go over it
        elif z > s and z < s + 0.45 and abs(n.z) < 0.6: lo = 0.10 * ss(0.16, 0.0, z - s) + 0.05 * ss(0.1, 0.5, n3(x * 11.0, y * 3.0, z * 1.5))                    # splashes round the house's foot
        yl = 0.26 * ss(0.05, 0.7, n3(x * 1.5, y * 1.5, z * 2.0 + 5)); c = toward(m, (0.80, 0.77, 0.66), yl); return [q * v * (1 - lo) for q in c] + [1 - 0.7 * lo]
    if nm == 'deck':
        w_ = 0.0
        for a, b, r in ((2.1, -0.75, 0.75), (1.35, 0.15, 0.70), (3.1, -0.75, 0.70), (4.0, 0.0, 0.70), (3.9, -1.0, 0.45), (4.0, 1.1, 0.45), (8.35, 0.2, 0.45)): w_ = max(w_, ss(r, 0.05, math.hypot(x - a, y - b)))      # walked and worked pale
        v = 0.96 + 0.10 * n3(x * 5.0, y * 5.0, 1.0) - 0.12 * ss(0.10, 0.6, n3(x * 9.0, y * 9.0, 6.0)); c = toward(m, (0.52, 0.27, 0.22), 0.55 * w_ * (0.6 + 0.4 * ss(-0.2, 0.4, n3(x * 6.0, y * 6.0, 3.0)))); e = 0.12 if z > zs(xs_) - 0.3 else 0.0
        return [q * v for q in toward(m, (0.55, 0.30, 0.26), max(0.55 * w_, e))][:3] + [min(1.0, v)] if w_ or e else [q * v for q in c] + [min(1.0, v)]
    if nm == 'inner': d = 0.12 * ss(0.05, 0.55, n3(x * 9.0, y * 3.0, z * 2.4)); v = (0.98 + 0.05 * n3(x * 4.0, y * 4.0, z * 4.0)) * (1 - d); return [v, v, v * (1 - 0.10 * d)]
    if nm in ('wood', 'wheel', 'teak'): g = 0.95 + 0.14 * n3(x * 3.0, y * 16.0, z * 16.0) + 0.06 * n3(x * 9.0, y * 40.0, z * 40.0); return [g, g, g]
    if nm == 'galv': v = 0.92 + 0.22 * n3(x * 11.0, y * 11.0, z * 11.0); return [v, v, v]
    if nm in ('alu', 'steel', 'check'): v = 0.95 + 0.16 * n3(x * 9.0, y * 9.0, z * 9.0); return [v, v, v * 1.01]
    if nm == 'iron': v = 0.9 + 0.5 * ss(0.0, 0.5, n3(x * 6.0, y * 6.0, z * 6.0)); return [v * 1.15, v, v * 0.92]
    if nm == 'board': st = ss(-0.05, 0.45, n3(x * 9.0, y * 9.0, 4.0)) * (0.55 if n.z > 0.5 else 0.25); v = 0.95 + 0.06 * n3(x * 20, y * 20, z * 20); return [q * v for q in toward(m, (0.60, 0.36, 0.30), 0.55 * st)]
    return None


# ---------- the inside: the cap, the bulwark's wall with its moulded shelf, the decks ----------
WX0, WX1 = 4.40, 6.40; WY = 1.28; WM = 5.40                    # the wheelhouse: its after wall, its front, half its width, its middle
WZF = 1.60                                                     # its walls' foot, under the deck
PLAN = [(WX0, -WY), (6.08, -WY), (6.33, -0.92), (WX1, -0.36), (WX1, 0.36), (6.33, 0.92), (6.08, WY), (WX0, WY)]       # counter-clockwise seen from above, from aft to starboard
INR = [(0.0, 0.056), (0.003, 0.074), (0.010, 0.084), (0.022, 0.083), (0.038, 0.073)]                   # the cap's inner half: under the sheer, in from the outside
WALL = [(0.130, 0.063), (0.240, 0.055), (0.252, 0.060), (0.262, 0.078), (0.275, 0.080), (0.330, 0.070), (0.430, 0.064), (0.505, 0.063)]     # the wall, the shelf moulded into it
def floor_u(part): return {'a':BW_H, 's':0.325, 'r':TOE}[part]
def in_rows(part):
    """the bulwark's inside from the cap down to the deck: (under the sheer, in from the outside)"""
    f = floor_u(part)
    if Q < 2: return [(0.0, 0.080), (f, 0.095)] if Q else [(f, 0.08)]
    w = [q for q in WALL if q[0] < f - 0.05]; d = interp(WALL, f) if f > 0.13 else 0.070
    return INR + w + [(f - 0.030, d + 0.004), (f - 0.010, d + 0.014), (f - 0.002, d + 0.028), (f, d + 0.045)]
_XL = {}
def x_lim(d):
    """the station whose inside, d in from the outside, comes to the centre line at the stem: forward of it there is no inside"""
    k = round(d, 4)
    if k not in _XL:
        lo, hi = 8.6, XF - 1e-3; f = lambda x: y_at(x, zs(x) - 0.05) - nrm(x, zs(x) - 0.05)[1] * d
        for _ in range(40):
            m = (lo + hi) / 2
            if f(m) > 0: lo = m
            else: hi = m
        _XL[k] = lo
    return _XL[k]
def inn(x, u, d):
    """the point u under the sheer and d in from the outside at station x, port side"""
    xl = x_lim(d); p = H.in_at(min(x, xl), zs(min(x, xl)) - u, d)
    if x > xl: p.y = 0.0
    return p
def house_y(x):
    """the wheelhouse's foot in plan: its half width at x"""
    c = corners()                                                 # (round the after corners, e_styrhus)
    if x < c[0][0]: a, b = next(((a, b) for a, b in zip(c[1:], c) if a[0] - 1e-9 <= x <= b[0]), (c[-1], c[-2])); return lerp(a[1], b[1], (x - a[0]) / (b[0] - a[0])) - 0.012
    if x < 6.08: return WY - 0.01
    if x < 6.33: return lerp(WY - 0.01, 0.91, (x - 6.08) / 0.25)
    return lerp(0.91, 0.35, (x - 6.33) / 0.07) if x < WX1 - 0.012 else 0.0
def deck_in(part): r = in_rows(part)[-1]; return r
def rdeck(x, y):
    """the raised deck's height at x, y: 5 cm of camber from the toe rail in"""
    yo = max(1e-3, inn(x, *deck_in('r')).y); return zs(x) - TOE + 0.05 * ss(0.0, 0.5, yo) * (1 - min(1.0, abs(y) / yo) ** 2)
def z_floor(x): return z_deck(x) if x <= X_ST0 else zs(x) - 0.325 if x <= X_ST1 else zs(x) - TOE

def stations():
    X = H.round_stations({2:27, 1:12, 0:8}[Q]); step = {2:0.128, 1:0.27, 0:0.62}[Q]; m = max(1, round((8.35 - XR) / step)); X += [XR + (8.35 - XR) * k / m for k in range(1, m + 1)]
    X += {2:[8.35 + 0.05 * k for k in range(1, 17)] + [9.17 + 0.03 * k for k in range(8)], 1:[8.6, 8.85, 9.05, 9.2, 9.3], 0:[8.8, 9.15]}[Q]; X += [XF - d for d in {2:(0.070, 0.052, 0.036, 0.022, 0.011, 0.004, 0.001), 1:(0.07, 0.03, 0.005), 0:(0.03,)}[Q]]
    sp = [XA, WX0 + 0.02, X_ST0, X_ST1, 6.08, 6.33, WX1 - 0.012, XF] + ([WX0 + 0.036, WX0 + RC] if Q == 2 else [WX0 + RC]) if Q else [XA, WX0 + 0.02, X_ST1, 6.33, XF]
    if Q == 2:
        sp += [X_KA - 0.0006, X_KA, X_KA + 0.05, X_KA + 0.10, X_KA + 0.16]; sp += [x_lim(d) for _, d in in_rows('r')]
        sp += stem_stations(lambda x: kb(x) + KH[3] if x >= X_KA else 0.0, [z_kn, lambda x: zs(x) - band_top(x), lambda x: zs(x) - band_top(x) + 0.004, lambda x: zs(x) - BAND[0] - 0.0012] + [lambda x, u=u: zs(x) - u for u in (FEND[0], BAND[0], 0.34, 0.255, 0.17, 0.085)], 7.6, XF - 0.004)
    else: sp += [X_KA - 0.0006, X_KA, X_KA + 0.16] + stem_stations(lambda x: kb(x) + KH[3] if x >= X_KA else 0.0, [lambda x: zs(x) - band_top(x), lambda x: zs(x) - BAND[0]] + ([z_kn, lambda x: zs(x) - FEND[0]] if Q else []), 7.6, XF - 0.004)
    g = {2:0.018, 1:0.06, 0:0.12}[Q]; X = [x for x in X if all(abs(x - s) > (g if 0.05 < x < 9.3 else 0.0006) for s in sp)] + sp
    return sorted(set(round(x, 5) for x in X if XA <= x <= XF))

HMAT = {'k':'af', 'b':'hull', 'l':'hull', 'f':'hull', 'n':'band', 'w':'white', 'e':'white'}; HKIND = {'k':1, 'b':1, 'l':1, 'f':1, 'n':2, 'w':3, 'e':3}
def hull_shell(M):
    """both sides round the stern in one, the keel and the stem's round nose, the band, the white bulwark with its rolled cap, the wall inside
    with its shelf, the working deck, the step up and the raised side decks and foredeck"""
    xs = stations(); hi = Q == 2; S = {}
    for x in xs:
        S[x] = []
        for y, z, k, o in section(x): n = nrm(min(x, XF - 0.0015), z); S[x].append((x_of(x, z) + n[0] * o, max(0.0, y + n[1] * o) if y > 0 and x > XA + 1e-9 else 0.0, z, k))
    for sg in (1, -1):
        for a, b in zip(xs, xs[1:]):
            Sa, Sb = S[a], S[b]; n = nrm((a + b) / 2, 2.0)
            for j in range(len(Sa) - 1):
                k = Sa[j][3]; aft = b <= X_KA + 1e-6; nose = k == 'k' and a > 7.9
                M.f([(q[0], sg * q[1], q[2]) for q in (Sa[j], Sb[j], Sb[j + 1], Sa[j + 1])], C[HMAT[k]], (n[0] * 0.3, 0, -1) if k == 'k' and aft else (1, 0, -1) if k == 'k' and j < 1 else (0.2, sg, -0.1) if k == 'k' else (n[0], sg * n[1], -0.15), 5 if nose else HKIND[k])
    # ---- inside: a wall and a deck for each part of her, a riser where one floor steps up to the next ----
    NS = {2:9, 1:3, 0:1}[Q]; parts = [('a', XA, WX0 + 0.02, lambda x: 0.0), ('a', WX0 + 0.02, X_ST0, house_y), ('s', X_ST0, X_ST1, house_y), ('r', X_ST1, XF, house_y)] if Q else [('a', XA, WX0 + 0.02, lambda x: 0.0), ('a', WX0 + 0.02, X_ST1, house_y), ('r', X_ST1, XF, house_y)]
    def prof(part, x, yi):
        e = V(S[x][-1][:3]); W = [e] + [inn(x, u, d) for u, d in in_rows(part)]; o = W[-1]; D = []
        for i in range(1, NS + 1): y = lerp(o.y, min(o.y, yi), i / NS); D.append(V((o.x, y, o.z if part != 'r' else o.z + 0.05 * ss(0.0, 0.5, o.y) * (1 - (y / max(o.y, 1e-3)) ** 2))))
        return W, D
    last = None
    for part, x0, x1, yi in parts:
        st = [x for x in xs if x0 - 1e-6 <= x <= x1 + 1e-6]; R = {}
        for x in st: y = yi(x) if x < WX1 - 0.013 or part != 'r' else (0.35 if x == st[0] else 0.0); R[x] = prof(part, x, y)
        fx = round(WX1 - 0.012, 5)
        for a, b in zip(st, st[1:]):
            Wa, Da = R[a]; Wb, Db = R[b]
            if b == fx and part == 'r': Wb, Db = prof(part, b, 0.35)                     # up to the house's front: its foot; forward of it the deck to the middle
            for A_, B_, m0 in ((Wa, Wb, 'white'), ([Wa[-1]] + Da, [Wb[-1]] + Db, 'deck')):
                for j in range(len(A_) - 1):
                    n = nrm((a + b) / 2, 2.2); up = m0 == 'deck' or (j <= 3 if hi else j == 0)
                    for sg in (1, -1): M.f([(q[0], sg * q[1], q[2]) for q in (A_[j], B_[j], B_[j + 1], A_[j + 1])], C[m0], (0, 0, 1) if up else (-n[0], -sg * n[1], 0.4))
        x = st[0]
        if last:                                                                   # the riser: between the lower floor's profile and this one's
            pa, pb = last, R[x]; lo = [p for p in pa[0]] + [pa[1][-1]]; up_ = [p for p in pb[0]] + [pb[1][-1]]; c = 0
            while c + 1 < min(len(lo), len(up_)) and (lo[c + 1] - up_[c + 1]).length < 1e-5: c += 1
            ring = [lo[c]] + lo[c + 1:] + list(reversed(up_[c + 1:]))
            if (lo[-1] - up_[-1]).length > 0.05:
                for sg in (1, -1): M.f([(p.x, sg * p.y, p.z) for p in ring], C['white'], (-1, 0, 0))
        last = R[st[-1]]
    return S

def nose_paint(M):
    """the stem's round nose: every band of the sides carried round it, cut where it passes (the sheer is straight over the last half metre)"""
    k5 = lambda: [f for f in M.bm.faces if f[M.kind] == 5]; q = lambda f, a, b: (f(b), b, (f(b) - f(a)) / (b - a))
    for z0, x0, s in [(Z_AF, XM, SLB), (Z_BT, XM, SLB), q(lambda x: zs(x) - BAND[0], 9.02, 9.22), q(lambda x: zs(x) - band_top(x) + 0.004, 9.02, 9.24)]:
        g = k5(); bmesh.ops.bisect_plane(M.bm, geom=g + list({e for f in g for e in f.edges}) + list({v for f in g for v in f.verts}), dist=1e-6, plane_co=(x0, 0, z0), plane_no=V((-s, 0, 1)).normalized())
    for f in k5():
        c = f.calc_center_median(); u = zs(min(c.x, XF)) - c.z; bt = band_top(min(c.x, XF)) - 0.004
        f.material_index = M.mi(C['white' if u < bt else 'band' if u < BAND[0] else 'hull' if c.z > paint_line(c.x, Z_BT) else 'boot' if c.z > paint_line(c.x, Z_AF) else 'af'])


def under_plates(M):
    """the hull behind the mark's black plate is taken away: nobody sees it, and the game reads the paint under the lettering from the faces that
    lie there (vessel3d.js stripPaint: with the white hull 5 mm behind the plate the mark got the wrong colour)"""
    for R in (MARKS,):
        e = 0.006; x0, x1, u0, u1 = R[0] + e, R[1] - e, R[2] + e, R[3] - e; sl = (zs(x1) - zs(x0)) / (x1 - x0); zt = lambda x, u: zs(x0) - u + sl * (x - x0)
        near = lambda f, g=0.0: x0 - g < f.calc_center_median().x < x1 + g and zt(f.calc_center_median().x, u1) - g < f.calc_center_median().z < zt(f.calc_center_median().x, u0) + g and abs(f.calc_center_median().y) > 0.4 and f.normal.y * f.calc_center_median().y > 0
        for co, no in (((x0, 0, 0), (1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((x0, 0, zs(x0) - u0), (-sl, 0, 1)), ((x0, 0, zs(x0) - u1), (-sl, 0, 1))):
            g = [f for f in M.bm.faces if near(f, 0.14)]; bmesh.ops.bisect_plane(M.bm, geom=g + list({e_ for f in g for e_ in f.edges}) + list({v for f in g for v in f.verts}), dist=1e-6, plane_co=co, plane_no=V(no).normalized())
        for f in M.bm.faces: f.normal_update()
        bmesh.ops.delete(M.bm, geom=[f for f in M.bm.faces if near(f)], context='FACES')


# ---------- the openings, and what sits on the outside ----------
def frame_at(x, z, sg):
    """a point on the outside, the way out, and two axes in the skin there: aft-forward and up"""
    p, n = skin(x, z, sg); u = V((0, 0, 1)).cross(n).normalized(); return p, n, u, n.cross(u).normalized()
def slot_ring(x, sg, o=0.0, g=0.0):
    zc = zs(x) - (SLOT[1] + SLOT[2]) / 2; p, n, u, v = frame_at(x, zc, sg); return p, n, u, v, rr(0, 0, SLOT[0] + 2 * g, SLOT[2] - SLOT[1] + 2 * g, 0.030 + g, 4)
def cutters():
    """the holes in the hull: the freeing slots through both skins, the portholes, the outlets (origin, u, v, outline, half depth)"""
    out = []
    for sg in (1, -1):
        for x in SLOTS: p, n, u, v, r = slot_ring(x, sg); out.append((p - n * 0.035, u, v, r, 0.075))
        for x, uu in PORTS: p, n, u, v = frame_at(x, zs(x) - uu, sg); out.append((p, u, v, circle(PORT_R, 24), 0.03))
    for x, sg, h, r in OUTS: p, n, u, v = frame_at(x, WLE + h, sg); out.append((p, u, v, circle(r, 12), 0.04))
    p, n, u, v = frame_at(EXH_W[0], WLE + EXH_W[2], EXH_W[1]); out.append((p, u, v, circle(0.046, 18), 0.05))
    return out

def rubber(A):
    """the black rubber fender along the joint between hull and deck, a hollow D with a rib along each edge, all the way round; the joints
    between its lengths, and the row of screw heads in the groove"""
    um = (FEND[0] + FEND[1]) / 2; hw = (FEND[0] - FEND[1]) / 2; P = thin_loop(H.sheer_line(um, 0.0, 0.025), {2:0.0012, 1:0.008, 0:0.018}[Q]); n = len(P)
    pr = [(-hw, -0.012), (-hw, 0.010), (-hw * 0.72, 0.022), (-hw * 0.42, 0.032), (0.0, 0.036), (hw * 0.42, 0.032), (hw * 0.72, 0.022), (hw, 0.010), (hw, -0.012)] if Q == 2 else [(-hw, -0.015), (-hw * 0.4, 0.034), (hw * 0.4, 0.034), (hw, -0.015)] if Q else [(-hw, -0.030), (-hw * 0.4, 0.034), (hw * 0.4, 0.034), (hw, -0.030)]
    R = []; O = []
    for i in range(n):
        t = (P[(i + 1) % n] - P[i - 1]); t.z = 0; o = V((-t.y, t.x, 0)).normalized(); o = o if o.dot(P[i] - V((min(8.2, max(1.3, P[i].x)), 0, 0))) > 0 else -o; O.append(o)
        R.append([A.v(P[i] + o * b + V((0, 0, a))) for a, b in pr])
    for i in range(n):
        j = (i + 1) % n
        for k in range(len(pr) - 1): da, db = pr[k + 1][0] - pr[k][0], pr[k + 1][1] - pr[k][1]; A.f([R[i][k], R[j][k], R[j][k + 1], R[i][k + 1]], C['rubber'], (O[i] + O[j]) * (da / 2) - V((0, 0, 1)) * db)
    if Q == 2:
        for i in [min(range(n), key=lambda k: (P[k] - V((x, sg * y_at(x, zs(x) - um), zs(x) - um))).length) for x in (1.45, 4.35, 7.2) for sg in (1, -1)]:       # the joints: a hair of a gap with an aluminium saddle over it
            t = (P[(i + 1) % n] - P[i - 1]).normalized(); A.kk = 1.0; rows = [[A.v(P[i] + t * e + O[i] * (b + 0.0022) + V((0, 0, a * 1.03))) for a, b in pr[1:-1]] for e in (-0.014, 0.014)]
            for k in range(len(rows[0]) - 1): da, db = pr[k + 2][0] - pr[k + 1][0], pr[k + 2][1] - pr[k + 1][1]; A.f([rows[0][k], rows[1][k], rows[1][k + 1], rows[0][k + 1]], C['alu'], O[i] * da - V((0, 0, 1)) * db)

def hull_fittings(A):
    """what sits in and on the outside: the slots' linings, the portholes' bronze-grey rings and dark glass, the outlets' flanges, the mark's
    black plates, the stem's towing eye, the draught marks"""
    if Q < 2:
        for sg in (1, -1):
            for x, uu in PORTS if Q else (): p, n = skin(x, zs(x) - uu, sg); lathe(A, p, n, [(-0.02, PORT_R), (0.024, PORT_R)], C['cabin'], 10)
            for x in SLOTS: p, n, u, v, r = slot_ring(x, sg); A.poly([p + n * 0.011 + u * a + v * b for a, b in rr(0, 0, SLOT[0], SLOT[2] - SLOT[1], 0.03, 1)], C['cabin'], n)
            if Q: skin_plate(A, H, MARKS, C['plate'], sg, n=4)
        return
    for sg in (1, -1):
        for x in SLOTS:
            p, n, u, v, r = slot_ring(x, sg); ring = [p + u * a + v * b for a, b in r]; k = len(ring); depth = 0.076; q = [w - n * depth for w in ring]; c = p - n * depth / 2
            for i in range(k): j = (i + 1) % k; mid = (ring[i] + ring[j]) / 2; A.poly([ring[i] + n * 0.0008, ring[j] + n * 0.0008, q[j], q[i]], C['white'], p - mid)
        for x, uu in PORTS:
            p, n, u, v = frame_at(x, zs(x) - uu, sg); lathe(A, p, n, [(-0.012, PORT_R + 0.004), (0.004, PORT_R + 0.026), (0.013, PORT_R + 0.024), (0.016, PORT_R + 0.012), (0.012, PORT_R - 0.004), (-0.004, PORT_R - 0.010), (-0.012, PORT_R - 0.012)], [C['steel']] * 4 + [C['frame']] * 2, 28, caps=False)
            for i in range(6): a = math.pi * i / 3 + 0.3; q = p + n * 0.0145 + (u * math.cos(a) + v * math.sin(a)) * (PORT_R + 0.018); lathe(A, q, n, [(0, 0.0055), (0.0025, 0.0045)], C['galv'], 7)
            lathe(A, p, n, [(-0.009, PORT_R - 0.010), (-0.007, PORT_R * 0.5), (-0.006, 0.002)], C['screen'], 24, caps=False)
        skin_plate(A, H, MARKS, C['plate'], sg, screws=C['steel'])
    def out(x, sg, h, r, mf, rf=0.013, depth=0.05):
        p, n, u, v = frame_at(x, WLE + h, sg); tube(A, [p + n * 0.003 + u * a + v * b for a, b in circle(r - 0.001, 14)], -n, depth, C['dark'], C['black']); lathe(A, p - n * 0.002, n, [(0.0, r + rf), (0.006, r + rf), (0.010, r + rf * 0.5), (0.008, r - 0.001)], mf, 18, caps=False)
    for x, sg, h, r in OUTS: out(x, sg, h, r, C['steel'])
    out(EXH_W[0], EXH_W[1], EXH_W[2], 0.046, C['steel'], 0.022, 0.12)
    # the towing eye in the stem: a galvanized staple on its plate, a shackle's pin through it
    z = 1.95; x = stem_x(z); d = V((1, 0, -0.42)).normalized(); c = V((x, 0, z)); up = V((0.42, 0, 1)).normalized(); obb(A, c + d * 0.004, d * 0.006, V((0, 0.032, 0)), up * 0.075, C['galv'], 0.003)
    sweep(A, bend([c + up * 0.045, c + up * 0.045 + d * 0.075, c - up * 0.045 + d * 0.075, c - up * 0.045], 0.035, 5), 0.010, C['galv'], 10)


# ---------- on deck ----------
HOLD = (2.35, 3.30, -0.55, 0.55); HC = (HOLD[0] + HOLD[1]) / 2                          # the hold's hatch: x from, to; y from, to
HATCH_F = (7.02, 7.52, -0.25, 0.25)                                                     # the forecabin's hatch in the foredeck
GUT = (1.00, 1.75); GX = (GUT[0] + GUT[1]) / 2; GUT_IN = 1.02                           # the boat's own gutting table over the starboard bulwark: x from, to; its inner edge
FIL = 2.05                                                                              # the fuel filler in the deck to port
POLE = (0.20, -0.62)                                                                    # the flagstaff on the starboard quarter (its station)
LAD = -0.86                                                                             # the boarding ladder on the stern to starboard (its middle)
RAIL_X = 5.55                                                                           # the foredeck's rail starts here
WIND = 8.62                                                                             # the anchor winch
def gunwale_y(x): return inn(x, 0.0, 0.052).y               # where things stand on the bulwark's cap
def cap_at(x, sg=1, d=0.052): p = inn(x, 0.0, d); return V((p.x, sg * p.y, p.z + 0.001))
def ybw(x): return inn(x, BW_H, 0.110).y                      # the bulwark's foot on the working deck
def gut_top(): return z_deck(GX) + 0.90
def fore_line():
    """the rail's foot along the cap from abreast of the wheelhouse to port, round the bow, back to starboard"""
    h = [cap_at(RAIL_X + (9.12 - RAIL_X) * k / 24) for k in range(25)]; a, b = h[-2], h[-1]; t = (b - a).normalized(); e = V((9.40, 0, zs(9.4) + 0.001)); c = b + t * ((e.x - b.x) / t.x); c.z = e.z
    h += [bez((b, c, e), k / 7) for k in range(1, 8)]; return h + [V((p.x, -p.y, p.z)) for p in reversed(h[:-1])]

def rails(A):
    """the galvanized tube rail round the foredeck, 62 cm over the cap, two bars under the top one; its after ends sloping down to the cap"""
    L_ = fore_line(); _, at, l = stretch(L_, 0, 0.1); g = C['galv']; hi = Q == 2; h = 0.62; up = V((0, 0, 1)); a0, a1 = 0.42, l - 0.42
    T = [at(0.0)] + [at(a0 + (a1 - a0) * k / (56 if hi else 14 if Q else 6)) + up * h for k in range((56 if hi else 14 if Q else 6) + 1)] + [at(l)]
    sweep(A, bend(T, 0.16, 6) if hi else T, 0.0165, g, 12 if hi else 4)
    if not Q: return
    for z, d in ((0.215, 0.146), (0.42, 0.285)): sweep(A, [at(d + (l - 2 * d) * k / (42 if hi else 14)) + up * z for k in range((42 if hi else 14) + 1)], 0.0115, g, 8 if hi else 3)
    n = 9
    for k in range(1, n):
        s = lerp(a0 + 0.10, a1 - 0.10, (k - 0.5) / (n - 1)); p = at(s); sweep(A, [p, p + up * h], 0.0135, g, 10 if hi else 3)
        if hi: foot(A, p, 0.034, g); [lathe(A, p + V((0.023 * math.cos(q), 0.023 * math.sin(q), 0.005)), up, [(0, 0.005), (0.0025, 0.004)], C['steel'], 6) for q in (0.5, 2.6, 4.7)]
    if hi: [foot(A, at(q), 0.034, g) for q in (0.0, l)]

def cleat_at(A, x, sg, l=0.22, d=0.052):
    """a horn cleat on the cap, lying the way the cap goes, on its pad"""
    p = cap_at(x, sg, d); q = cap_at(x + 0.03, sg, d) - cap_at(max(0.0, x - 0.03), sg, d); t = q.normalized()
    if Q == 2: obb(A, p + V((0, 0, 0.003)), t * (l * 0.33), V((-t.y, t.x, 0)) * 0.026, (0, 0, 0.004), C['steel'], 0.002); F.cleat(A, p + V((0, 0, 0.006)), (0, 0, 1), t, l, C['steel'])
    elif Q: obox(A, p + V((0, 0, 0.02)), t * (l / 2), V((-t.y, t.x, 0)) * 0.013, (0, 0, 0.012), C['steel'])

def sheathing(A, X, sg, down, m, inner=0.060):
    """thin stainless plate screwed over the cap and down the outside, where the gear comes over it"""
    um = [0.004, 0.012, 0.030, 0.050] + [0.050 + (down - 0.050) * k / 3 for k in (1, 2, 3)]; e = 0.0028; R = []
    for x in X:
        r = [inn(x, u - e, d - 0.002) for u, d in ((0.022, 0.088), (0.006, 0.0885), (0.0, 0.075), (0.0, inner))]; r += [inn(x, -e, 0.040)]
        for u in um:
            o = -0.012 * ss(0.022, 0.004, u) - 0.012 * ss(0.012, 0.0, u); q = skin(x, zs(x) - u, 1, o + e)[0]; r.append(q)
        R.append([A.v((p.x, sg * p.y, p.z)) for p in r])
    k = len(R[0])
    for i in range(len(R) - 1):
        n = nrm((X[i] + X[i + 1]) / 2, 2.4)
        for j in range(k - 1): w = (-1.0, 0.6) if j < 1 else (-0.4, 1.0) if j < 2 else (0.0, 1.0) if j < 4 else (0.5, 1.0) if j < 6 else (1.0, 0.25); A.f([R[i][j], R[i + 1][j], R[i + 1][j + 1], R[i][j + 1]], m, (n[0] * w[0], sg * n[1] * w[0], w[1]))
    if Q == 2:
        for i in range(1, len(X), 2):
            for u in (down - 0.022,): p, n = skin(X[i], zs(X[i]) - u, sg, e + 0.0005); lathe(A, p, n, [(0, 0.006), (0.002, 0.0045)], C['galv'], 7)

def hold_hatch(A):
    """the hold's hatch: a moulded coaming with a rounded foot, the lid of checker plate with its turned-down edge, hinges aft, two clamps and
    flush lifting rings"""
    x0, x1, y0, y1 = HOLD; zd = z_deck(HC); zt = zd + 0.225; hi = Q == 2; w = C['white']; ck = C['check']
    if not hi: abox(A, x0, x1, y0, y1, zd - 0.03, zt, w if Q else ck); Q and A.poly([(x0, y0, zt + 0.002), (x1, y0, zt + 0.002), (x1, y1, zt + 0.002), (x0, y1, zt + 0.002)], ck, (0, 0, 1)); return
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; lx, ly = x1 - x0, y1 - y0; zz = lambda x: z_deck(x) - zd
    R = lambda g, r, z, follow=0.0: [(x, y, z + follow * zz(x)) for x, y in rrect(cx, cy, lx + 2 * g, ly + 2 * g, r, 5)]
    F.loft(A, [R(0.050, 0.10, zd - 0.004, 1), R(0.030, 0.09, zd + 0.006, 1), R(0.012, 0.08, zd + 0.022, 1), R(0.004, 0.075, zd + 0.05, 1), R(-0.010, 0.07, zd + 0.178)], lambda i: w, cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.2)))
    F.loft(A, [R(-0.004, 0.055, zt - 0.052), R(0.0, 0.055, zt - 0.050), R(0.0, 0.055, zt - 0.005), R(-0.005, 0.050, zt)], lambda i: ck, cap0=True, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, (mid.z - zt + 0.026) * 8)))
    F.tread_plate(A, x0 + 0.03, x1 - 0.03, y0 + 0.03, y1 - 0.03, zt, ck, inside=lambda x, y: all(math.hypot(x - a, y - b) > 0.085 for a, b in ((x1 - 0.13, -0.32), (x1 - 0.13, 0.32))), pitch=0.058, L=0.030, w=0.008, h=0.0018)
    for y in (-0.32, 0.32):                                                                       # the lifting rings in their cups
        c = V((x1 - 0.13, y, zt)); lathe(A, c, (0, 0, 1), [(0.0015, 0.055), (0.0035, 0.053), (0.002, 0.045), (-0.006, 0.042), (-0.007, 0.004)], C['steel'], 20, caps=False); F.atorus(A, c + V((0, 0, 0.002)), (0, 0.10, 1), 0.030, 0.0045, lambda a: C['steel'], seg=20, rseg=6)
        obb(A, V((x0 - 0.008, y, zt - 0.022)), (0.012, 0, 0), (0, 0.055, 0), (0, 0, 0.030), C['steel'], 0.004); sweep(A, [(x0 - 0.018, y - 0.06, zt - 0.004), (x0 - 0.018, y + 0.06, zt - 0.004)], 0.0085, C['steel'], 10)
        c = V((x1 + 0.010, y * 0.75, zt - 0.040)); obb(A, c, (0.010, 0, 0), (0, 0.022, 0), (0, 0, 0.040), C['steel'], 0.003); sweep(A, bend([c + V((0.012, 0, -0.03)), c + V((0.030, 0, 0.0)), c + V((0.022, 0, 0.047)), c + V((-0.025, 0, 0.049))], 0.012, 3), 0.0065, C['steel'], 8)
    sweep(A, [V(p) + V((0, 0, 0.003)) for p in R(-0.012, 0.068, zt - 0.058)], 0.006, C['rubber'], 6, closed=True)

def gutting_table(A):
    """the boat's own gutting table over the starboard bulwark: a tray of aluminium with its lip and its spout over the side, a white board to cut on,
    the knives and the steel in their rack, two legs on the cap and two on the deck, the wash hose's gun on its hook"""
    x0, x1 = GUT; zt = gut_top(); yo = -(max(hbs(x0), hbs(x1)) + 0.03); yi = -GUT_IN; s = C['alu']; hi = Q == 2
    if not hi: abox(A, x0, x1, yo, yi, zt - 0.03, zt, s); [sweep(A, [(x, yi - 0.05, z_deck(x)), (x, yi - 0.05, zt)], 0.018, s, 4 if Q else 3) for x in (x0 + 0.08, x1 - 0.08)]; return
    rim = 0.055; o = rrect(GX, (yo + yi) / 2, x1 - x0, yi - yo, 0.05, 5); ins = lambda d: rrect(GX, (yo + yi) / 2, x1 - x0 - 2 * d, yi - yo - 2 * d, max(0.012, 0.05 - d), 5); lip = lambda y: rim * ss(yo + 0.02, yo + 0.16, y)
    ring = lambda P, f: [(x, y, f(y)) for x, y in P]
    F.loft(A, [ring(ins(0.004), lambda y: zt - 0.016), ring(o, lambda y: zt - 0.010), ring(o, lambda y: zt + lip(y) - 0.004), ring(ins(0.003), lambda y: zt + lip(y)), ring(ins(0.009), lambda y: zt + lip(y))], lambda i: s, cap0=True, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, -0.3 if mid.z < zt - 0.011 else 2.0 if min(mid.x - x0, x1 - mid.x, mid.y - yo, yi - mid.y) > 0.004 else 0.1)))
    F.loft(A, [ring(ins(0.009), lambda y: zt + lip(y)), ring(ins(0.012), lambda y: zt + lip(y) - 0.004), ring(ins(0.016), lambda y: zt + 0.012 * ss(0, 0.02, lip(y))), ring(ins(0.030), lambda y: zt)], lambda i: s, cap0=False, cap1=False, out=lambda mid, cc: V((cc.x - mid.x, cc.y - mid.y, 0.6))); A.poly(ring(ins(0.030), lambda y: zt), s, (0, 0, 1))
    b = C['board']; F.loft(A, [[(x, y, z) for x, y in rrect(GX - 0.10, (yo + yi) / 2 + 0.02, 0.44 - g, 0.36 - g, 0.03, 4)] for z, g in ((zt + 0.0005, 0), (zt + 0.018, 0), (zt + 0.021, 0.008))], lambda i: b, cap0=False, cap1=True)
    # the knives in their rack on the inner lip, the steel, the fish pick
    rbox(A, x1 - 0.30, x1 - 0.06, yi + 0.000, yi + 0.020, zt - 0.045, zt - 0.022, b, 0.003)
    for k, (l, m) in enumerate(((0.115, C['black']), (0.105, C['wood']), (0.11, C['orange']))): x = x1 - 0.11 - 0.065 * k; obb(A, (x, yi + 0.011, zt + 0.018), (0.010, 0, 0), (0, 0.007, 0), (0, 0, l * 0.36), m, 0.003); obb(A, (x, yi + 0.011, zt - 0.085), (0.010, 0, 0), (0, 0.0012, 0), (0, 0, 0.062), C['steel'], 0.0006)
    # the frame: angle bearers, legs with their feet, a shelf rail for the hose
    for x in (x0 + 0.09, x1 - 0.09):
        rbox(A, x - 0.016, x + 0.016, yo + 0.05, yi - 0.012, zt - 0.046, zt - 0.014, s, 0.004); c = cap_at(x, -1); sweep(A, [c, V((c.x, c.y, zt - 0.04))], 0.0165, s, 12); foot(A, c, 0.034, s)
        f = V((x, yi - 0.055, z_deck(x))); sweep(A, [f, V((x, f.y, zt - 0.04))], 0.0165, s, 12); foot(A, f, 0.042, s); w = H.in_at(x, zs(x) - 0.20, 0.060); sweep(A, [V((x, f.y, zt - 0.16)), V((x, -w.y, zs(x) - 0.20))], 0.0105, s, 8)
    zl = z_deck(GX) + 0.30; sweep(A, [(x0 + 0.09, yi - 0.055, zl), (x1 - 0.09, yi - 0.055, zl)], 0.0125, s, 10)
    # the wash hose with its gun, hung on the table's fore leg
    q = V((x1 - 0.09, yi - 0.03, zt - 0.20)); sweep(A, [q + V((0, -0.02, 0.06)), q + V((0, 0.03, 0.05)), q + V((0, 0.035, 0.075))], 0.005, C['steel'], 6)
    obb(A, q + V((0, 0.030, -0.005)), (0.016, 0, 0), (0, 0.016, 0), (0, 0, 0.055), C['yellow'], 0.005); lathe(A, q + V((0, 0.030, 0.045)), (0.0, 0.75, 0.65), [(0, 0.017), (0.05, 0.015), (0.075, 0.021), (0.085, 0.018)], C['black'], 12)
    H_ = [q + V((0, 0.030, -0.055)), q + V((0.005, 0.030, -0.22)), V((x1 - 0.05, yi - 0.02, z_deck(x1) + 0.10)), V((x1 + 0.03, yi - 0.10, z_deck(x1) + 0.016)), V((x1 + 0.20, yi - 0.28, z_deck(x1 + .2) + 0.014)), V((x1 + 0.33, yi - 0.40, z_deck(x1 + .3) + 0.014))]; sweep(A, [V((*catmull([(p.x, p.y) for p in H_], 6)[k], catmull([(p.z, 0) for p in H_], 6)[k][0])) for k in range(31)], 0.0115, C['hose'], 9)
    lathe(A, H_[-1] - V((0, 0, 0.014)), (0, 0, 1), [(-0.002, 0.040), (0.006, 0.038), (0.012, 0.024), (0.030, 0.020), (0.034, 0.012)], C['steel'], 14)

def stern_gear(A):
    """the flagstaff with the stern light, the ladder over the stern (FOR-2013-11-22-1404 § 63: its lowest rung at least 30 cm under the water, with
    hand holds), the quarters' cleats"""
    hi = Q == 2; s = C['steel']; up = V((0, 0, 1)); px, _ = POLE; f = cap_at(px, -1); h = V((f.x - 0.085, f.y, zs(px) + 1.17))
    sweep(A, [f, h], 0.0125, s, 10 if hi else 3)
    if Q: F.stern_lantern(A, V((h.x, h.y, zs(px) + 1.212)), (-1, 0, 0), C['lampW'], C['frame'])
    if hi: ax = (h - f).normalized(); foot(A, f, 0.040, s); lathe(A, f, ax, [(0.004, 0.022), (0.11, 0.021), (0.114, 0.013)], s, 14); lathe(A, f + ax * 0.08 + V((0, 0.021, 0)), (0, 1, 0), [(0, 0.008), (0.014, 0.008)], C['chrome'], 8); lathe(A, h - ax * 0.10 + V((0.0, 0.013, 0)), (0, 1, 0), [(0, 0.004), (0.022, 0.004), (0.026, 0.010)], s, 8)
    if not Q: return
    zt = zs(0.05); W = 0.19; pts = []; za, zb = zt + 0.30, WLE - 0.42
    q0 = [skin(stern_x(y, zs(0.1) - 0.10), zs(0.1) - 0.10, -1)[0] for y in (LAD - W, LAD + W)]; al = (q0[1] - q0[0]); al.z = 0; al = al.normalized(); n = V((al.y, -al.x, 0)); n = n if n.x < 0 else -n
    mid = (q0[0] + q0[1]) / 2; off_ = max((q - mid).dot(n) for q in [skin(stern_x(y, z), z, -1, 0.036 if abs(zs(0.1) - z - 0.5925) < 0.05 else 0.0)[0] for y in (LAD - W, LAD, LAD + W) for z in (zs(0.1) - 0.1, zs(0.1) - 0.59, 1.75)]) + 0.036
    st = []
    for e in (-1, 1):
        a = mid + al * (W * e); o = a + n * off_; i = a - n * (0.075 if e < 0 else 0.078); T = [V((i.x, i.y, zt + 0.004)), V((i.x, i.y, za - 0.10)), V((lerp(i.x, o.x, 0.5), lerp(i.y, o.y, 0.5), za)), V((o.x, o.y, za - 0.10)), V((o.x, o.y, zt - 0.06)), V((o.x, o.y, zb))]
        P_ = bend(T, 0.055, 6) if hi else T; st.append((T[3], T[5])); sweep(A, P_, 0.0165, s, 10 if hi else 3)
        if hi:
            foot(A, T[0], 0.032, s); lathe(A, T[5], (0, 0, -1), [(0, 0.0165), (0.012, 0.0165), (0.020, 0.010)], C['rubber'], 10)
            for z in (zs(0.1) - 0.30, WL + 0.34): p, m = skin(stern_x(abs(a.y), z), z, -1); w = V((o.x, o.y, z)); sweep(A, [p, w], 0.010, s, 8); lathe(A, p, m, [(-0.003, 0.024), (0.006, 0.022), (0.010, 0.012)], s, 12)
    for r in (-0.36, -0.08, 0.20, 0.48, 0.76):
        z = WLE + r; a, b = [V((p.x, p.y, z)) for p, _ in st]; sweep(A, [a, b], 0.0115, s, 8 if hi else 3)
        if hi: obb(A, (a + b) / 2 + up * 0.012, (b - a) * 0.42, n * 0.026, up * 0.005, C['check'], 0.002)

def anchor_gear(A):
    """on the foredeck: the electric winch, the chain to the roller over the stem, the bitts, the fairleads on the bow's cap, the hatch down to the
    cabin, the vents, a coil of mooring rope and the orange buoy fenders lashed to the rail"""
    hi = Q == 2; s = C['steel']; up = V((0, 0, 1)); g = C['galv']; zw = rdeck(WIND, 0)
    if Q == 0: return
    if not hi:
        _, at, l = stretch(fore_line(), 0, 0.1)
        for q_, sg in ((0.225, 1), (0.775, -1)): lathe(A, at(l * q_) + V((0, -sg * 0.135, 0.40)), (0, 0, -1), [(-0.118, 0.03), (-0.07, 0.10), (0.0, 0.122), (0.07, 0.10), (0.125, 0.03)], C['buoy'], 9)
        abox(A, WIND - 0.14, WIND + 0.14, -0.20, 0.20, zw - 0.01, zw + 0.20, g); obox(A, (9.22, 0, zs(9.3) + 0.05), (0.28, 0, 0), (0, 0.05, 0), (0, 0, 0.03), s); x0, x1, y0, y1 = HATCH_F; abox(A, x0, x1, y0, y1, rdeck(7.2, 0) - 0.02, rdeck(7.2, 0) + 0.075, C['white'])
        for sg in (1, -1): sweep(A, [(8.05, sg * 0.36, rdeck(8.05, 0.36)), (8.05, sg * 0.36, rdeck(8.05, 0.36) + 0.22)], 0.04, g, 5)
        return
    # the winch: a cast bed, the gear case with its ribbed lid, the motor's drum along her, the gypsy to starboard and the warping head to port
    c = V((WIND, 0, zw)); rbox(A, WIND - 0.17, WIND + 0.15, -0.115, 0.115, zw - 0.02, zw + 0.026, g, 0.010); rbox(A, WIND - 0.095, WIND + 0.095, -0.080, 0.080, zw + 0.02, zw + 0.215, g, 0.026); rbox(A, WIND - 0.085, WIND + 0.085, -0.070, 0.070, zw + 0.213, zw + 0.226, g, 0.006)
    lathe(A, c + V((-0.10, 0, 0.115)), (-1, 0, 0), [(0, 0.062), (0.010, 0.062), (0.012, 0.055), (0.135, 0.055), (0.150, 0.044), (0.154, 0.010)], C['black'], 20)
    lathe(A, c + V((0, 0.075, 0.135)), (0, 1, 0), [(0, 0.040), (0.022, 0.040), (0.026, 0.078), (0.040, 0.078), (0.052, 0.047), (0.090, 0.042), (0.118, 0.066), (0.130, 0.067), (0.134, 0.030)], s, 22)
    lathe(A, c + V((0, -0.075, 0.135)), (0, -1, 0), [(0, 0.040), (0.018, 0.040), (0.022, 0.086), (0.036, 0.086), (0.046, 0.058), (0.062, 0.058), (0.072, 0.086), (0.086, 0.086), (0.092, 0.030), (0.108, 0.026)], s, 22)
    for k in range(5): a = 2 * math.pi * k / 5; obb(A, c + V((0.062 * math.cos(a), -0.129, 0.135 + 0.062 * math.sin(a))), V((-math.sin(a), 0, math.cos(a))) * 0.010, (0, 0.010, 0), V((math.cos(a), 0, math.sin(a))) * 0.006, s, 0.002)
    lathe(A, c + V((-0.06, 0.092, 0.03)), up, [(0, 0.012), (0.05, 0.012)], s, 8); sweep(A, bend([c + V((-0.06, 0.092, 0.075)), c + V((-0.10, 0.092, 0.135)), c + V((-0.19, 0.092, 0.20))], 0.03, 4), 0.008, s, 8)           # the brake's lever
    zr_ = zs(XF - 0.05) + 0.030
    F.bow_roller(A, (8.98, 0, rdeck(8.98, 0)), (XF + 0.06, 0, zr_), g, C['rubber'], R=0.038, W=0.115, deck=lambda x: rdeck(min(x, 9.2), 0) + 0.001, x_end=XF - 0.02)
    chain(A, [c + V((0.03, -0.129, 0.205)), V((WIND + 0.20, -0.070, zw + 0.175)), V((9.05, -0.006, rdeck(9.05, 0) + 0.105)), V((XF - 0.06, 0, zr_ + 0.052))], g, pitch=0.037, sag=0.012, seg=7); lathe(A, (WIND - 0.02, -0.135, zw), up, [(-0.002, 0.052), (0.008, 0.050), (0.030, 0.038), (0.034, 0.030), (0.012, 0.026)], g, 16, caps=False); sweep(A, [c + V((-0.022, -0.133, 0.075)), (WIND - 0.022, -0.134, zw + 0.012)], 0.010, g, 7)
    # the bitts, a pair of posts each side with their cross pins; the fairleads on the cap
    for sg in (1, -1):
        F.bitts(A, 7.98, sg * 0.52, rdeck(7.98, 0.52) - 0.004, g, h=0.24, r=0.036, gap=0.15, along=(1, -sg * 0.28))
        x = 8.60; p = cap_at(x, sg, 0.045); t = (cap_at(x + 0.03, sg, 0.045) - cap_at(x - 0.03, sg, 0.045)).normalized(); w = V((-t.y, t.x, 0)); obb(A, p + up * 0.004, t * 0.085, w * 0.028, up * 0.006, g, 0.003)
        for e in (1, -1): b = p + t * (0.062 * e) + up * 0.006; sweep(A, bend([b, b + up * 0.052, b - t * (0.045 * e) + up * 0.060], 0.025, 5), 0.0105, g, 9)
        for x, l in ((0.62, 0.24), (4.90, 0.22)): cleat_at(A, x, sg, l)
        cleat_at(A, 7.15, sg, 0.22)
        F.mushroom_vent(A, (6.86, sg * 0.62, rdeck(6.86, 0.62) - 0.003), s, r=0.046, h=0.075)
    # the cabin's hatch: moulded coaming, a tinted pane in an aluminium frame, hinges aft
    x0, x1, y0, y1 = HATCH_F; cx, cy = (x0 + x1) / 2, 0; zh_ = rdeck(cx, 0) + 0.085; R = lambda g_, r, z, fo=0: [(x, y, z if not fo else rdeck(x, y) + z) for x, y in rrect(cx, cy, x1 - x0 + 2 * g_, y1 - y0 + 2 * g_, r, 5)]
    F.loft(A, [R(0.040, 0.10, -0.003, 1), R(0.018, 0.085, 0.010, 1), R(0.006, 0.075, 0.035, 1), R(0.0, 0.07, zh_ - 0.022)], lambda i: C['white'], cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.2)))
    F.loft(A, [R(0.008, 0.075, zh_ - 0.021), R(0.012, 0.075, zh_ - 0.017), R(0.012, 0.075, zh_ - 0.004), R(0.007, 0.070, zh_), R(-0.026, 0.045, zh_)], lambda i: C['alu'], cap0=True, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, (mid.z - zh_ + 0.012) * 10))); F.loft(A, [R(-0.026, 0.045, zh_), R(-0.029, 0.042, zh_ - 0.003)], lambda i: C['alu'], cap0=False, cap1=False, out=lambda mid, cc: V((cc.x - mid.x, cc.y - mid.y, 0.2))); A.poly(R(-0.029, 0.042, zh_ - 0.003), C['screen'], up)
    for y in (-0.15, 0.15): obb(A, (x0 - 0.020, y, zh_ - 0.012), (0.024, 0, 0), (0, 0.028, 0), (0, 0, 0.007), C['alu'], 0.003); lathe(A, (x1 - 0.055, y, zh_ - 0.003), up, [(0, 0.015), (0.006, 0.014), (0.008, 0.006)], C['black'], 12)
    # rope: a hank of green on the rail, a coil on the deck; two orange buoys lashed to the rail
    L_ = fore_line(); _, at, l = stretch(L_, 0, 0.1); p = at(l * 0.36) + up * 0.62; t = (at(l * 0.36 + 0.05) - at(l * 0.36 - 0.05)).normalized(); w = V((t.y, -t.x, 0)); w = w if w.x < 0 or abs(w.y) > 0.3 and w.y < 0 else -w
    for k in range(9):
        a = 0.011 * (k - 4); r = 0.20 + 0.035 * hsh(k); d = 0.105 + 0.02 * hsh(k + 9); sweep(A, [p + t * (a * (1.5 if math.sin(q) < 0 else 0.7) + d * 0.55 * math.sin(q * 0.5) * math.cos(q * 0.5) * 2 * (1 if k % 2 else 0.8)) + w * (0.024 * math.cos(q) + (0.012 if k % 2 else 0.0)) + up * (-r + (r + 0.022) * math.cos(q)) for q in [2 * math.pi * j / 13 for j in range(13)]], 0.0085, C['green'], 5, closed=True)
    for j in range(4): z = -0.055 - 0.018 * j; sweep(A, [p + t * (0.060 * math.cos(q)) + w * (0.040 * math.sin(q)) + up * z for q in [2 * math.pi * i / 12 for i in range(12)]], 0.0085, C['green'], 5, closed=True)
    coil(A, (7.66, -0.62, rdeck(7.66, 0.62) + 0.002), 0.17, 0.011, 5.4, C['rope'], 16, 5, tail=(7.90, -0.50, rdeck(7.9, 0.5) + 0.012))
    for q_, sg in ((0.225, 1), (0.775, -1)):
        p = at(l * q_); i_ = V((0, -sg, 0)); c = p + i_ * 0.135 + up * 0.36; ax = V((0.10, 0.0, -1)).normalized(); r = 0.115
        lathe(A, c + up * (-ax.z * 0) + ax * -0.22, ax, [(0.0, 0.016), (0.040, 0.026), (0.050, 0.030)] + [(0.050 + r * 1.12 * (1 - math.cos(math.radians(k))), max(0.030, r * math.sin(math.radians(k)))) for k in range(20, 171, 15)] + [(0.050 + r * 2.24, 0.02)], [C['frame'], C['frame']] + [C['buoy']] * 12, 17)
        e = c - ax * 0.215; sweep(A, [e, p + up * 0.62 + i_ * 0.018, p + up * 0.64, p + up * 0.62 - i_ * 0.020, p + up * 0.60, e + ax * 0.01], 0.0055, C['rope'], 6)

def deck_fittings(A):
    """what stands on the decks and the cap besides"""
    hi = Q == 2; up = V((0, 0, 1)); s = C['steel']
    hold_hatch(A); gutting_table(A); stern_gear(A); anchor_gear(A); rails(A)
    if not hi: return
    sheathing(A, [3.34 + 0.07 * k for k in range(13)], -1, 0.36, s)                                          # at the hauler to starboard
    sheathing(A, [stern_x(y, 2.40) for y in (0.0, 0.12, 0.24, 0.36, 0.47)], 1, 0.045, s); sheathing(A, [stern_x(y, 2.40) for y in (0.0, 0.12, 0.24, 0.36, 0.47)], -1, 0.045, s)       # and in the middle of the stern, where the nets and the lines run out
    # the fuel filler in the deck to port; the flush hatch over the rudder gear; the fish chute's plug
    fx, fy = FIL, ybw(FIL) - 0.12; zf = z_deck(fx); lathe(A, (fx, fy, zf), up, [(-0.003, 0.052), (0.006, 0.050), (0.009, 0.040), (0.007, 0.036), (0.011, 0.033), (0.012, 0.010)], s, 22); lathe(A, (fx, fy, zf + 0.0072), up, [(0, 0.0385), (0.0014, 0.0385)], C['red'], 22, caps=False); obb(A, (fx, fy, zf + 0.013), (0.024, 0, 0), (0, 0.0035, 0), (0, 0, 0.004), C['dark'], 0.001)
    hx, hy, r = 0.62, 0.0, 0.21; zf = z_deck(hx)
    F.loft(A, [[(x, y, z_deck(x) + h) for x, y in rrect(hx, hy, 2 * r + g, 2 * r + g, 0.05, 5)] for h, g in ((-0.002, 0.050), (0.006, 0.044), (0.008, 0.036))], lambda i: C['alu'], cap0=False, cap1=True); F.tread_plate(A, hx - r + 0.01, hx + r - 0.01, -r + 0.01, r - 0.01, zf + 0.0095, C['check'], pitch=0.052, L=0.026, w=0.007, h=0.0016)


# ---------- the wheelhouse: moulded walls with round-cornered panes in rubber, the red brim, the aluminium door; the helm as on the photographs ----------
SINK = 0.30                                                     # its sole lies this far under the working deck
LEAN = 0.14                                                     # its front leans forward from the sill up
BRIM_O, BRIM_H = 0.17, 0.20                                     # the brim: how far its edge stands out from the walls, how high its face
BRIM_R = [0.07, 0.13, 0.13, 0.22, 0.22, 0.13, 0.13, 0.07]       # how round its corners are, in the plan's order
DOOR_W, DOOR_H = 0.32, 1.55                                     # the sliding door aft: half its opening; the opening over the deck
def z_wh(): return z_deck(WM) - SINK
def wh_z():
    z0 = z_wh(); return z0, z0 + 1.20, z0 + 1.80, z0 + 2.00     # the sole, the sills, the windows' heads, the roof's underside
def lean(x, z): _, zs_, _, zr_ = wh_z(); return LEAN * ss(5.45, 6.08, x) * max(0.0, z - zs_) / (zr_ - zs_)
SILL = 0.10                                                     # the door's coaming over the deck
RC = 0.06                                                       # the after corners are moulded round, not sharp (every photo; and nobody leaning on the rail in a sea goes through one)
def corners():
    """the points round the after corner to port, from the side to the after wall (one bevel in the middle version, none afar)"""
    n = {2:3, 1:1, 0:0}[Q]; return [(WX0 + RC * (1 - math.sin(math.radians(90 * k / n))), WY - RC * (1 - math.cos(math.radians(90 * k / n)))) for k in range(n + 1)] if n else [(WX0, WY)]
def hplan(): c = corners(); return [(c[0][0], -WY)] + PLAN[1:7] + c + [(x, -y) for x, y in c[:0:-1]]
def aft_wall(): return 6 + len(corners())                       # the after wall's number, and how far to port its first point lies in from the full width
def aft_u(): return WY - corners()[-1][1]
def house(): z0, zs_, zh_, zr_ = wh_z(); return House(hplan(), z0, WZF if Q == 2 else z_deck(WX0) - 0.08, zs_, zh_, zr_, lean, 0.055)       # (afar its foot stops just under the deck: the coarse hull is narrower than it)
def bays():
    z0, a, b, _ = wh_z(); s = [('win', 0.28, 0.72, a - 0.02, b, 0.055), ('win', 0.98, 1.60, a - 0.02, b, 0.055)]; e = corners()[0][0] - WX0; p = [('win', 1.68 - w[2], 1.68 - w[1], w[3], w[4], w[5]) for w in s]; s = [('win', w[1] - e, w[2] - e, w[3], w[4], w[5]) for w in s]; n = len(corners()) - 1; k = aft_u()
    zd = z_deck(WX0); return [s, [('win', 0.070, 0.368, a, b, 0.055)], [('win', 0.070, 0.494, a, b, 0.055)], [('win', 0.075, 0.645, a, b, 0.055)], [('win', 0.070, 0.494, a, b, 0.055)], [('win', 0.070, 0.368, a, b, 0.055)], p] + [None] * n + [
                              [('win', 0.20 - k, 0.72 - k, z0 + 1.36, b, 0.050), ('door', WY - DOOR_W - k, WY + DOOR_W - k, zd + SILL, zd + DOOR_H), ('win', 1.84 - k, 2.36 - k, z0 + 1.36, b, 0.050)]] + [None] * n
def hdict(): return dict(C, gasket=C['frame'], leaf=C['alu'], lin=C['inner'])
def crown(x, y): _, _, _, zr_ = wh_z(); return zr_ + BRIM_H + 0.05 * (1 - min(1.0, (y / WY) ** 2))          # the roof's top

def wheelhouse(A, G):
    hi = Q == 2; h = house(); z0, zs_, zh_, zr_ = wh_z(); c = hdict()
    windows(A, G, h, bays(), C['white'], C['inner'], C['frame'], C['glass'], hi, 0.22, zs_)
    top = [(x + lean(x, zr_), y) for x, y in PLAN]
    mould_roof(A, top, zr_, BRIM_H, 0.05, C['band'], C['white'], C['inner'], over=BRIM_O, r=BRIM_R, fine=hi, div=0.17 if hi else 0.0)
    if not hi:                                                  # a dark cabin behind the panes
        I = [tuple(h.P(i, 0.0, z0, 0.060)[:2]) for i in range(h.n)]; f = lambda p, z: (p[0] + lean(p[0], z) * (0.5 if z < zr_ else 1.0), p[1], z)
        for a, b in zip(I, I[1:] + I[:1]): A.poly([f(a, zs_ - 0.1), f(b, zs_ - 0.1), f(b, zr_), f(a, zr_)], C['cabin'], (b[1] - a[1], -(b[0] - a[0]), 0))
        zd = z_deck(WX0); x = WX0 + 0.006; A.poly([(x, q * DOOR_W, z) for q, z in ((-1, zd + SILL), (1, zd + SILL), (1, zd + DOOR_H), (-1, zd + DOOR_H))], C['alu'], (-1, 0, 0)); A.poly([(x - 0.004, q * (DOOR_W - 0.07), z) for q, z in ((-1, zd + 0.75), (1, zd + 0.75), (1, zd + DOOR_H - 0.09), (-1, zd + DOOR_H - 0.09))], C['screen'], (-1, 0, 0))
        return
    # where the walls meet the decks: the bead of white sealant over the joint, up over the steps with them
    W = [(WX0, -DOOR_W - 0.05)] + [(x, -y) for x, y in corners()[::-1]] + [(lerp(WX0 + RC, 6.08, k / 24), -WY) for k in range(1, 25)] + [PLAN[2], PLAN[3]]; pts = []
    for sg in (1, -1):
        pts = []
        for (x0, y0), (x1, y1) in zip(W, W[1:]):
            n = max(1, round(math.hypot(x1 - x0, y1 - y0) / 0.09))
            for k in range(n + (1 if (x1, y1) == W[-1] else 0)): x, y = lerp(x0, x1, k / n), lerp(y0, y1, k / n); zf = z_deck(x) if x <= X_ST0 else zs(x) - 0.325 if x < X_ST1 else rdeck(min(x, WX1 - 0.02), abs(y)); pts.append(V((x, sg * -y, zf + 0.002)))
        P = []
        for a, b in zip(pts, pts[1:]):
            P.append(a)
            if abs(b.z - a.z) > 0.06: xs = X_ST0 if a.x <= X_ST0 < b.x else X_ST1; P += [V((xs - 0.004, a.y, a.z)), V((xs - 0.004, b.y, b.z))]
        sweep(A, P + [pts[-1]], 0.012, C['white'], 6)
    # wipers on the three front panes, the lights under the brim fore and aft, the hand rails down the sides
    wipers(A, h, [(2, 0.28, 0.20), (3, 0.150, 0.108), (4, 0.28, 0.36)], c)
    flood(A, (WX1 + LEAN + 0.06, 0.0, zr_ - 0.105), (1, 0, -0.45), C, post=zr_ - 0.02, w=0.135, h=0.026); flood(A, (WX0 - 0.055, 0.0, zr_ - 0.100), (-1, 0, -0.5), C, post=zr_ - 0.02, w=0.135, h=0.026)
    for sg in (1, -1):
        z = zs_ - 0.115; y = WY + 0.058; sweep(A, bend([(4.56, sg * WY, z - 0.02), (4.56, sg * y, z), (5.95, sg * y, z), (5.95, sg * WY, z - 0.02)], 0.05, 5), 0.0135, C['steel'], 10)
        for x in (5.02, 5.49): sweep(A, [(x, sg * WY, z - 0.02), (x, sg * y, z)], 0.0095, C['steel'], 8)
        for x in (4.56, 5.02, 5.49, 5.95): lathe(A, (x, sg * WY, z - 0.02), (0, sg, 0), [(-0.002, 0.028), (0.005, 0.027), (0.008, 0.013)], C['steel'], 14)
    # the upright grab rail by the after corner to port, for the step up to the side deck
    y = WY - 0.075; za, zb = z_deck(WX0) + 0.72, z_deck(WX0) + 1.42; sweep(A, bend([(WX0, y, za), (WX0 - 0.070, y, za), (WX0 - 0.070, y, zb), (WX0, y, zb)], 0.045, 5), 0.0135, C['steel'], 10)
    for z in (za, zb): lathe(A, (WX0, y, z), (-1, 0, 0), [(-0.002, 0.028), (0.005, 0.027), (0.008, 0.013)], C['steel'], 14)
    # the louvres under the after windows: the engine room's air to starboard, the cabin's to port; the socket for the shore cable, the name plate's place left bare
    louvre(A, (WX0, -0.62, z0 + 0.58), (-1, 0, 0), (0, 1, 0), 0.30, 0.18, C['alu'], C['dark'], 6)
    q = V((WX0, 0.56, z0 + 0.62)); obb(A, q - V((0.020, 0, 0)), (0.022, 0, 0), (0, 0.038, 0), (0, 0, 0.044), C['frame'], 0.008); lathe(A, q - V((0.041, 0, -0.004)), (-1, 0, -0.25), [(0, 0.026), (0.010, 0.026), (0.013, 0.020)], C['black'], 14)
    # the box with the hauler's lever and stop button, on the house's after corner to starboard where the fisher stands (photo 02)
    q = V((WX0 - 0.055, -1.135, z0 + 1.18)); obb(A, q, (0.055, 0, 0), (0, 0.085, 0), (0, 0, 0.115), C['alu'], 0.008); obb(A, q + V((-0.0565, 0, 0)), (0.0015, 0, 0), (0, 0.074, 0), (0, 0, 0.104), C['check'], 0.001)
    lathe(A, q + V((-0.057, 0.036, 0.055)), (-1, 0, 0), [(0, 0.020), (0.006, 0.020), (0.008, 0.013), (0.022, 0.017), (0.027, 0.012)], [C['yellow'], C['yellow'], C['red'], C['red']], 16); lathe(A, q + V((-0.057, -0.034, 0.010)), (-1, 0, 0), [(0, 0.019), (0.014, 0.014)], C['rubber'], 14); sweep(A, [q + V((-0.066, -0.034, 0.010)), q + V((-0.125, -0.034, 0.040))], 0.006, C['steel'], 8); lathe(A, q + V((-0.122, -0.034, 0.038)), (-0.9, 0, 0.45), [(0, 0.008), (0.010, 0.016), (0.026, 0.016), (0.034, 0.007)], C['black'], 12)
    for y in (-0.03, 0.0, 0.03): sweep(A, bend([q + V((0.0, y, -0.112)), q + V((0.0, y, -0.20)), q + V((0.060, y, -0.26))], 0.04, 4), 0.009, C['black'], 8)

def back_door(A, G):
    """the sliding door of aluminium: the frame round the opening, the leaf running inside the wall with its pane over a pressed plate, the
    long handles, the sill's plate; one step down inside"""
    if Q < 2: return
    h = house(); zd = z_deck(WX0); iw = aft_wall(); u0, u1, za, zb = WY - DOOR_W - aft_u(), WY + DOOR_W - aft_u(), zd + SILL, zd + DOOR_H; al = C['alu']; P = lambda u, z, d: h.P(iw, u, z, d); out = V((-1, 0, 0))
    for a, b in (((u0, za), (u0, zb)), ((u0, zb), (u1, zb)), ((u1, zb), (u1, za))):                                 # the frame: an angle over the wall's edge
        s = (P(*b, 0) - P(*a, 0)).normalized(); w = V((0, s.z, -s.y)); w = w if (P(*a, 0) + w * 0.1 - P((u0 + u1) / 2, (za + zb) / 2, 0)).length > (P(*a, 0) - P((u0 + u1) / 2, (za + zb) / 2, 0)).length else -w
        m = (P(*a, 0) + P(*b, 0)) / 2; l = (P(*b, 0) - P(*a, 0)).length / 2 + 0.032; obb(A, m + w * 0.011 + out * 0.003, s * l, w * 0.021, out * 0.004, al, 0.002); obb(A, m - w * 0.004 - out * 0.026, s * (l - 0.034), w * 0.004, out * 0.028, al, 0.001)
    m = (P(u0, za, 0) + P(u1, za, 0)) / 2; obb(A, m + V((0.012, 0, -0.004)), (0.060, 0, 0), (0, DOOR_W + 0.035, 0), (0, 0, 0.006), C['check'], 0.003); sweep(A, [m + V((-0.050, -DOOR_W - 0.02, -0.004)), m + V((-0.050, DOOR_W + 0.02, -0.004))], 0.006, C['check'], 8)
    # the leaf: 34 mm of aluminium, 5 cm in; the pane over the middle, the plate under it with its pressed cross
    lf = Leaf(h, iw, u0 - 0.03, u1 + 0.03, za + 0.004, zb + 0.02, off=0.062, t=0.028); L_ = lf.w; wn = ('win', 0.105, L_ - 0.105, za + 0.62, zb - 0.085, 0.030)
    windows(A, G, lf, [[wn]], al, al, C['frame'], C['glass'], True, 0.3)
    q = lambda u, z, o=0.0: lf.P(0, u, z, -o); e = V((0, -1, 0)); c = (q(0.105, za + 0.09) + q(L_ - 0.105, za + 0.54)) / 2; hw, hh = (L_ - 0.21) / 2, 0.225
    F.loft(A, [[c + e * a + V((0, 0, b)) + out * o for a, b in rr(0, 0, 2 * (hw - g), 2 * (hh - g), 0.03, 4)] for o, g in ((0.0, 0.0), (0.0035, 0.003), (0.0035, 0.020), (0.001, 0.026))], lambda i: al, cap0=False, cap1=False, out=lambda mid, cc: V((-1, 0, 0))); A.poly([c + e * a + V((0, 0, b)) + out * 0.001 for a, b in rr(0, 0, 2 * (hw - 0.026), 2 * (hh - 0.026), 0.03, 4)], al, out)
    for a, b in (((-hw + 0.05, -hh + 0.05), (hw - 0.05, hh - 0.05)), ((-hw + 0.05, hh - 0.05), (hw - 0.05, -hh + 0.05))): sweep(A, [c + e * a[0] + V((0, 0, a[1])) + out * 0.0012, c + e * b[0] + V((0, 0, b[1])) + out * 0.0012], 0.006, al, prof=[(-0.012, -0.001), (-0.004, 0.003), (0.004, 0.003), (0.012, -0.001)], up=out)
    for o in (0.0, -0.030):                                                                                          # a long handle on each side, by the edge that leads
        s = 1 if o == 0.0 else -1; a, b = q(0.062, za + 0.66, o), q(0.062, za + 0.94, o); sweep(A, bend([a, a + out * (0.036 * s), b + out * (0.036 * s), b], 0.018, 4), 0.0075, C['steel'], 8)
    k = q(0.062, za + 0.56, 0.0); lathe(A, k, out, [(0, 0.016), (0.004, 0.015), (0.006, 0.009)], C['steel'], 14); obb(A, k + out * 0.007, (0.001, 0, 0), (0, 0.0016, 0), (0, 0, 0.006), C['dark'], 0.0005)
    rbox(A, WX0 + 0.056, WX0 + 0.10, -DOOR_W - 0.05, DOOR_W + 0.55, zb + 0.012, zb + 0.052, al, 0.004)              # the rail it hangs in
    z0 = z_wh(); rbox(A, WX0 + 0.115, WX0 + 0.40, -DOOR_W - 0.02, DOOR_W + 0.02, z0 + 0.002, z0 + 0.185, C['wood'], 0.006); rbox(A, WX0 + 0.12, WX0 + 0.41, -DOOR_W, DOOR_W, z0 + 0.185, z0 + 0.193, C['check'], 0.003)

# ---------- the helm to starboard ----------
SKIP = (5.45, -0.62); SEAT = (5.00, -0.62)                      # where the skipper stands; the seat
WHEEL_R = 0.19
def wheel_c(): return V((5.90, -0.90, z_wh() + 0.80))           # the wheel: low on the console's face to starboard, so the screens and the panel are clear of it (photo 34)
CON = (5.985, 6.30)                                             # the console's after face; where it meets the front
def pan(u, v, o=0.0):
    """on the red panel: u across (y), v up its slope from its foot, o off it"""
    a = V((6.030, 0, z_wh() + 0.835)); d = V((0.150, 0, 0.250)).normalized(); n = V((-d.z, 0, d.x)); return a + d * v + n * o + V((0, u, 0)), d, n
SCRN = [((6.072, -0.440, 1.080), 0.140, 0.098), ((6.100, -0.125, 1.075), 0.118, 0.092)]                              # the plotter and the sounder on their board: the middle of each (z over the sole), half its width and height
def scr_at(k):
    c, w, h = SCRN[k]; c = V((c[0], c[1], c[2] + z_wh())); eye = V((SKIP[0], SKIP[1], z_wh() + 1.60)); f = (eye - c); f.z *= 0.72; f = f.normalized(); r = f.cross(V((0, 0, 1))).normalized(); return c, f, r.cross(f).normalized() * 1.0, w, h
def _up(u): return u if u.z > 0 else -u
def plot_face(o): c, f, u, w, h = scr_at(0); return face(c + _up(u) * 0.012, f, _up(u), w - 0.028, h - 0.026, o)
def vhf_c(): return V((6.225, -0.705, z_wh() + 1.133)), V((-0.92, 0.06, 0.38)).normalized()
def vhf_face(o):
    c, f = vhf_c(); s = V((0, 0, 1)).cross(f).normalized(); u = f.cross(s); return face(c + s * 0.0 + u * 0.0, f, u, 0.043, 0.020, o)

def mfd(A, k, m_screen):
    """a chart plotter or a sounder: the case with its rounded edge, the screen, the keys down its right side, the yoke under it"""
    c, f, u, w, h = scr_at(k); u = _up(u); r = u.cross(f); R = lambda g, o: [c + r * a + u * b + f * o for a, b in rr(0, 0, 2 * (w - g), 2 * (h - g), 0.016, 3)]
    F.loft(A, [R(0.012, -0.055), R(0.004, -0.040), R(0.0, -0.010), R(0.002, 0.0), R(0.008, 0.003)], lambda i: C['bezel'], cap0=True, cap1=True)
    q = face(c + u * 0.012, f, u, w - 0.028, h - 0.026, 0.0050); A.poly(q, m_screen, f)
    for i in range(7): p = c + r * (lerp(-w + 0.045, w - 0.045, i / 6)) - u * (h - 0.016) + f * 0.0042; obb(A, p, r * 0.008, u * 0.0042, f * 0.0014, C['switch'], 0.001)
    y0, y1 = [c + r * (s * (w + 0.007)) for s in (-1, 1)]
    for p in (y0, y1): lathe(A, p - r * 0.004 - f * 0.025, r, [(-0.006, 0.012), (0.012, 0.012), (0.014, 0.009)], C['black'], 10)
    b = c - u * (h + 0.022) - f * 0.025; sweep(A, bend([y0 - f * 0.025, y0 - u * (h + 0.022) - f * 0.025, y1 - u * (h + 0.022) - f * 0.025, y1 - f * 0.025], 0.02, 3), 0.006, C['black'], prof=[(-0.012, -0.002), (0.012, -0.002), (0.012, 0.002), (-0.012, 0.002)], up=f); return b

def helm(A, G):
    """the console in white with its varnished edges, the red panel with the breakers and the engine's instruments, the wooden wheel under it, two
    screens on a slanting board, the autopilot, the radio and the compass on the shelf under the windows, the throttle to starboard"""
    z0, zs_, zh_, zr_ = wh_z(); w, wd = C['inner'], C['wood']; hi = Q == 2
    if not hi: return
    xa, xb = CON; y0, y1 = -WY + 0.075, -0.04; zt = z0 + 0.80; fx = lambda y, d=0.062: 6.40 - d if abs(y) < 0.36 else lerp(6.40 - d, 6.33 - d, (abs(y) - 0.36) / 0.56) if abs(y) < 0.92 else lerp(6.33 - d, 6.08 - d * 0.6, (abs(y) - 0.92) / 0.36)
    # the console's body: its face, the kick space, the side to the companionway; the shelf of varnished wood along the front, following the walls
    A.poly([(xa, y0, z0 + 0.09), (xa, y1, z0 + 0.09), (xa, y1, zt), (xa, y0, zt)], w, (-1, 0, 0)); A.poly([(xa + 0.05, y0, z0), (xa + 0.05, y1, z0), (xa + 0.05, y1, z0 + 0.09), (xa + 0.05, y0, z0 + 0.09)], C['dark'], (-1, 0, 0)); A.poly([(xa, y0, z0 + 0.09), (xa, y1, z0 + 0.09), (xa + 0.05, y1, z0 + 0.09), (xa + 0.05, y0, z0 + 0.09)], w, (0, 0, -1))
    A.poly([(xa, y1, z0 + 0.09), (fx(y1), y1, z0 + 0.09), (fx(y1), y1, zt), (xa, y1, zt)], w, (0, 1, 0)); rbox(A, xa - 0.014, xa + 0.10, y0, y1 + 0.012, zt - 0.004, zt + 0.022, wd, 0.008); sweep(A, [(xa - 0.003, y1 + 0.003, z0 + 0.09), (xa - 0.003, y1 + 0.003, zt)], 0.014, wd, 8)
    zsh = z0 + 1.095; Y = [-1.062, -0.92, -0.36, 0.0, 0.36, 0.92, WY - 0.075]; ya = lambda y: 6.176 if y < -0.30 else 6.215
    for a, b in zip(Y, Y[1:]):
        if b - a < 0.01: continue
        xa0, xb0 = min(ya(a), fx(a) - 0.002), min(ya(b), fx(b) - 0.06)
        for z, d in ((zsh, 1), (zsh - 0.022, -1)): A.poly([(xa0, a, z), (xb0, b, z), (fx(b), b, z), (fx(a), a, z)], wd, (0, 0, d))
        A.poly([(xa0, a, zsh), (xb0, b, zsh), (xb0, b, zsh - 0.022), (xa0, a, zsh - 0.022)], wd, (-1, 0, 0)); sweep(A, [(xa0 - 0.002, a, zsh + 0.004), (xb0 - 0.002, b, zsh + 0.004)], 0.009, wd, 8)
        A.poly([(fx(a) - 0.002, a, z0), (fx(b) - 0.002, b, z0), (fx(b) - 0.002, b, zsh), (fx(a) - 0.002, a, zsh)], w, (-1, 0, 0))                                        # the bulkhead under the windows
    A.poly([(fx(y0) - 0.002, y0, z0), (fx(-1.062) - 0.002, -1.062, z0), (fx(-1.062) - 0.002, -1.062, zsh), (fx(y0) - 0.002, y0, zsh)], w, (-1, 0.3, 0))
    # the red panel on its box: the black breaker board with three rows, the instruments to starboard of it, the red alarm lamp and the start key
    u0, u1, L_ = -1.036, -0.598, 0.270; b = 0.010; q = [pan(u, v)[0] for u, v in ((u1, 0), (u0, 0), (u0, L_), (u1, L_))]; _, d, n = pan(0, 0); A.poly([p + n * b for p in q], C['panel'], n)
    for i in range(4): a, e = q[i], q[(i + 1) % 4]; A.poly([a + n * b, e + n * b, e - n * 0.004, a - n * 0.004], C['panel'], (a + e) / 2 - sum(q, V()) / 4)
    A.poly([(q[0].x, u1, q[0].z), (q[3].x, u1, q[3].z), (6.26, u1, q[3].z), (6.26, u1, q[0].z)], w, (0, 1, 0)); A.poly([(q[0].x, u0, q[0].z), (q[3].x, u0, q[3].z), (6.19, u0, q[3].z), (6.19, u0, q[0].z)], w, (0, -1, 0)); A.poly([(q[3].x, u0, q[3].z), (q[3].x, u1, q[3].z), (6.28, u1, q[3].z), (6.19, u0, q[3].z)], w, (0, 0, 1))
    bd = [(-0.612, 0.026), (-0.838, 0.026), (-0.838, 0.246), (-0.612, 0.246)]; c0 = [pan(u, v, b)[0] for u, v in bd]; F.loft(A, [c0, [p + n * 0.005 for p in c0]], lambda i: C['black'], cap0=False, cap1=True, out=lambda mid, cc: mid - cc + n * 0.02)
    for r, k in ((0.056, 6), (0.109, 6)): switches(A, lambda u, r=r: pan(u, r, b + 0.005)[0], n, d, [lerp(-0.818, -0.632, i / (k - 1)) for i in range(k)], C, on=lambda i, r=r: (i * 7 + int(r * 100)) % 5 != 2)
    for k in range(10): p = pan(lerp(-0.822, -0.628, k / 9), 0.162, b + 0.005)[0]; lathe(A, p, n, [(0, 0.007), (0.007, 0.006), (0.009, 0.004)], C['switch'], 8)
    for u in (-0.678, -0.734): p = [pan(u + a, 0.208 + v, b + 0.0056)[0] for a, v in ((0.024, -0.020), (-0.024, -0.020), (-0.024, 0.020), (0.024, 0.020))]; A.poly(p, C['mark'], n); g = pan(u, 0.198, b + 0.0062)[0]; A.poly([g + V((0, 0.0012, 0)), g - V((0, 0.0012, 0)), g + d * 0.024 + V((0, -0.010, 0))], C['needle'], n)
    for u in (-0.778, -0.798, -0.818): lathe(A, pan(u, 0.208, b + 0.005)[0], n, [(0, 0.0065), (0.003, 0.0055)], C['lampG'] if u > -0.81 else C['lampR'], 10)
    gp = [(-0.848, 0.060), (-1.026, 0.060), (-1.026, 0.246), (-0.848, 0.246)]; c0 = [pan(u, v, b)[0] for u, v in gp]; F.loft(A, [c0, [p + n * 0.004 for p in c0]], lambda i: C['dark'], cap0=False, cap1=True, out=lambda mid, cc: mid - cc + n * 0.02)
    for u, v, R, nd in ((-0.880, 0.211, 0.020, 120), (-0.937, 0.211, 0.020, 95), (-0.994, 0.211, 0.020, 100), (-0.902, 0.125, 0.042, 150), (-0.988, 0.128, 0.027, 70)): gauge(A, pan(u, v, b + 0.004)[0], n, d, R, C, nd)
    g = pan(-0.985, 0.030, b)[0]; lathe(A, g, n, [(0, 0.018), (0.004, 0.018), (0.008, 0.013), (0.014, 0.012), (0.017, 0.006)], [C['chrome'], C['chrome'], C['lampR'], C['lampR']], 16); g = pan(-0.900, 0.030, b)[0]; lathe(A, g, n, [(0, 0.014), (0.006, 0.013), (0.008, 0.005)], C['chrome'], 14); obb(A, g + n * 0.016, V((0, 0.0025, 0)), d * 0.010, n * 0.011, C['chrome'], 0.001); sweep(A, [g + n * 0.026, g + n * 0.020 - d * 0.03, g + n * 0.012 - d * 0.055], 0.0028, C['yellow'], 5)
    # the board for the screens, slanting, on its brackets; the screens turned to the skipper
    f0, f1 = V((6.005, -0.590, zt + 0.055)), V((6.245, -0.590, zt + 0.150)); e = (f1 - f0).normalized(); m = (f0 + f1) / 2 + V((0, 0.275, 0)); obb(A, m, e * 0.130, (0, 0.272, 0), V((-e.z, 0, e.x)) * 0.010, wd, 0.005); obb(A, f0 + V((0.002, 0.275, 0.016)), e * 0.008, (0, 0.272, 0), V((-e.z, 0, e.x)) * 0.014, wd, 0.004)
    for y in (-0.56, -0.07): F.prism_side(A, [(6.01, zt + 0.02), (6.235, zt + 0.02), (6.235, zt + 0.140), (6.01, zt + 0.050)], y - 0.008, y + 0.008, wd)
    for k in (0, 1): s = mfd(A, k, C['screen']); t = V((s.x, s.y, m.z + (s.x - m.x) * (e.z / e.x) + 0.009)); lathe(A, t, (s - t), [(0, 0.040), (0.006, 0.038), (0.010, 0.016), (max(0.012, (s - t).length), 0.016)], C['black'], 14); sweep(A, bend([s + V((0.04, 0.02, 0.03)), s + V((0.075, 0.03, -0.02)), V((6.225, s.y + 0.05, m.z + 0.045)), V((6.235, s.y + 0.06, zt + 0.03))], 0.04, 4), 0.005, C['black'], 6)
    # on the shelf: the radio with its handset, the autopilot, the compass; paper charts to port, a mug
    vc, vf = vhf_c(); vu = vf.cross(V((0, 0, 1)).cross(vf)); A.poly(vhf_face(0.0756 - 0.075 + 0.0366), C['screen'], vf); s = V((0, 0, 1)).cross(vf).normalized(); obb(A, vc, vf * 0.036, s * 0.078, vu * 0.031, C['dark'], 0.006)
    for a in (-0.058, 0.060): lathe(A, vc + vf * 0.035 + s * a, vf, [(0, 0.012), (0.011, 0.011)], C['black'], 12)
    hs = V((6.02, -WY + 0.078, z0 + 1.48)); obb(A, hs, (0.024, 0, 0), (0, 0.016, 0), (0, 0, 0.048), C['black'], 0.008); obb(A, hs + V((0, -0.012, 0.01)), (0.012, 0, 0), (0, 0.010, 0), (0, 0, 0.026), C['steel'], 0.002); K_ = []
    for k in range(121): t = k / 120; p = bez((hs - V((0, 0, 0.048)), hs + V((0.05, 0.10, -0.46)), vc - s * 0.05 - vf * 0.02), t); a = t * 2 * math.pi * 15; K_.append(p + V((0.008 * math.cos(a), 0.008 * math.sin(a), 0)))
    sweep(A, K_, 0.0025, C['black'], 4)
    ap, af = V((6.215, -0.905, zsh + 0.042)), V((-0.90, 0.20, 0.38)).normalized(); s2 = V((0, 0, 1)).cross(af).normalized(); u2 = af.cross(s2); obb(A, ap, af * 0.028, s2 * 0.080, u2 * 0.036, C['dark'], 0.006); A.poly(face(ap - s2 * 0.018, af, u2, 0.034, 0.014, 0.0286), C['dial'], af); lathe(A, ap + af * 0.028 + s2 * 0.048, af, [(0, 0.017), (0.012, 0.015), (0.014, 0.010)], C['black'], 16)
    for k in range(5): obb(A, ap + af * 0.029 + s2 * lerp(-0.055, 0.02, k / 4) - u2 * 0.024, s2 * 0.006, u2 * 0.004, af * 0.0016, C['mark'], 0.001)
    cb = V((6.262, -0.300, zsh)); lathe(A, cb, (0, 0, 1), [(0, 0.060), (0.010, 0.060), (0.028, 0.050), (0.038, 0.050), (0.042, 0.045)], C['dark'], 20); lathe(A, cb, (0, 0, 1), [(0.040, 0.0455), (0.054, 0.042), (0.066, 0.033), (0.074, 0.020), (0.077, 0.004)], C['screen'], 20)
    for k, (a, dz) in enumerate(((0.04, 0.0), (-0.01, 0.006))): c = V((6.276, 0.19, zsh + 0.003 + dz)); t = V((math.cos(a), math.sin(a), 0)); w_ = V((-t.y, t.x, 0)); obb(A, c, t * 0.046, w_ * 0.13, (0, 0, 0.003), C['board'], 0.001)
    # the wheel, the throttle on the starboard side of the console, the bow thruster's little lever
    wc = wheel_c(); ax = V((-1.0, 0, 0.18)).normalized(); spoke_wheel(A, wc, ax, WHEEL_R, C, 6, 0.26); sweep(A, [wc - ax * 0.02, V((xa + 0.005, wc.y, wc.z - 0.015))], 0.022, C['steel'], 12); lathe(A, (xa, wc.y, wc.z - 0.015), (-1, 0, 0), [(0, 0.060), (0.010, 0.056), (0.016, 0.034)], C['dark'], 18)
    t = V((xa - 0.004, -0.545, z0 + 0.66)); obb(A, t, (0.012, 0, 0), (0, 0.050, 0), (0, 0, 0.085), C['steel'], 0.005)                                                 # two levers, throttle and gear, on a plate in the console's face
    for y, a, m in ((-0.024, 0.55, C['red']), (0.024, 0.30, C['black'])): p = t + V((-0.012, y, -0.01)); e2 = V((-math.cos(a), 0, math.sin(a))); lathe(A, p, (-1, 0, 0), [(0, 0.015), (0.006, 0.013)], C['chrome'], 12); sweep(A, [p, p + e2 * 0.105], 0.0055, C['chrome'], 8); lathe(A, p + e2 * 0.10, e2, [(0, 0.009), (0.010, 0.016), (0.026, 0.016), (0.034, 0.008)], m, 12)
    rbox(A, xa - 0.012, xa + 0.002, -0.46, -0.10, z0 + 0.16, z0 + 0.70, wd, 0.005); lathe(A, (xa - 0.012, -0.14, z0 + 0.45), (-1, 0, 0), [(0, 0.008), (0.012, 0.007), (0.016, 0.013), (0.022, 0.010)], C['brass'], 12)                                              # a locker door in it

def room(A, G):
    """what is seen of the room itself: the sole, the engine's casing with the dry stack in it, the seat, the bench and table to port, the doors down to
    the forecabin, the panel overhead"""
    if not Q: return
    z0, zs_, zh_, zr_ = wh_z(); w, wd = C['inner'], C['wood']; I = house().inner(); A.poly([(x, y, z0) for x, y in I], C['sole'], (0, 0, 1))
    if Q == 1:
        # the game takes its deck map and what a limb can hit from this middle version (vessel3d.js deckMap): the sole, the casing, the bench, the seat, the bulkhead
        for x0, x1, y0, y1, zb, m in ((STACK[0] - 0.14, STACK[0] + 0.17, STACK[1] - 0.15, STACK[1] + 0.15, zr_ - z0 - 0.004, w), (4.90, 5.98, 0.78, WY - 0.057, 0.36, wd), (4.90, 5.98, 0.76, WY - 0.057, 0.455, C['canvas']),
                                      (4.90, 5.98, WY - 0.13, WY - 0.061, 0.90, C['canvas']), (6.311, 6.333, -0.02, 0.62, 1.075, wd), (SEAT[0] - 0.05, SEAT[0] + 0.05, SEAT[1] - 0.05, SEAT[1] + 0.05, 0.62, C['steel']), (SEAT[0] - 0.21, SEAT[0] + 0.21, SEAT[1] - 0.22, SEAT[1] + 0.22, 0.72, C['cush']),
                                      (CON[0], 6.06, -WY + 0.075, -0.04, 0.80, w), (6.06, 6.27, -0.92, -0.04, 0.80, w)):
            rbox(A, x0, x1, y0, y1, z0 + (0.361 if zb in (0.455, 0.90) else 0.62 if zb == 0.72 else 0.002), z0 + zb, m, 0)
        return
    rbox(A, STACK[0] - 0.14, STACK[0] + 0.17, STACK[1] - 0.15, STACK[1] + 0.15, z0 + 0.002, zr_ - 0.004, w, 0.012)
    F.helm_seat(A, (SEAT[0], SEAT[1], z0), (1, 0, 0), 0.72, C['steel'], C['cush'])
    # the bench along the port side with its cushions, the back against the wall under the windows
    x0, x1, y0, y1 = 4.90, 5.98, 0.76, WY - 0.057; rbox(A, x0, x1, y0 + 0.02, y1, z0 + 0.002, z0 + 0.36, wd, 0.008)
    for k in range(2):
        a, b = lerp(x0, x1, k / 2) + 0.006, lerp(x0, x1, (k + 1) / 2) - 0.006; F.loft(A, [[(x, y, z0 + 0.36 + dz) for x, y in rrect((a + b) / 2, (y0 + y1) / 2, b - a - g, y1 - y0 - g, 0.05, 4)] for dz, g in ((0.001, 0.02), (0.012, 0.0), (0.070, 0.0), (0.090, 0.030), (0.095, 0.09))], lambda i: C['canvas'], cap0=False, cap1=True)
        F.loft(A, [[(x, y1 - 0.004 - dz, z) for x, z in rr((a + b) / 2, z0 + 0.70, b - a - g, 0.40 - g, 0.05, 4)] for dz, g in ((0.0, 0.02), (0.012, 0.0), (0.050, 0.0), (0.068, 0.030), (0.072, 0.09))], lambda i: C['canvas'], cap0=False, cap1=True)
    # the two narrow doors down to the forecabin, a curtain behind the panes (photo 11)
    xf = 6.335 - 0.012; rbox(A, xf - 0.012, xf + 0.010, -0.02, 0.62, z0 + 0.004, z0 + 1.075, wd, 0.004)
    for s in (0, 1): a = 0.01 + 0.305 * s; rbox(A, xf - 0.028, xf - 0.010, a, a + 0.295, z0 + 0.03, z0 + 1.045, wd, 0.004); A.poly([(xf - 0.0300, y, z) for y, z in ((a + 0.055, z0 + 0.16), (a + 0.240, z0 + 0.16), (a + 0.240, z0 + 0.97), (a + 0.055, z0 + 0.97))], C['curtain'], (-1, 0, 0)); lathe(A, (xf - 0.028, 0.315 + (0.020 if s else -0.040), z0 + 0.60), (-1, 0, 0), [(0, 0.007), (0.010, 0.006), (0.014, 0.011), (0.020, 0.008)], C['brass'], 10)
    # overhead: a wooden beam with the clock and the barometer over the middle pane, a dome light
    for y in (-0.10, 0.10): lathe(A, (6.40, y, (zh_ + zr_) / 2 + 0.005), (-1, 0, -0.1), [(-0.02, 0.058), (0.018, 0.058), (0.024, 0.050), (0.018, 0.047), (0.018, 0.0004)], [C['brass']] * 3 + [C['mark']], 20); [sweep(A, [(6.3805, y, (zh_ + zr_) / 2 + 0.004), (6.3805, y + 0.030 * math.cos(a), (zh_ + zr_) / 2 + 0.004 + 0.030 * math.sin(a))], 0.0018, C['black'], 4) for a in ((0.6, 2.2) if y > 0 else (1.1,))]
    lathe(A, (5.35, -0.10, zr_ - 0.002), (0, 0, -1), [(0, 0.085), (0.014, 0.085), (0.026, 0.074), (0.034, 0.045), (0.036, 0.004)], [C['steel'], C['lens'], C['lens'], C['lens']], 20)

STACK = (4.58, 0.55)                                            # the dry exhaust's casing up through the house
def lamp_z(): _, _, zh_, zr_ = wh_z(); return (zh_ + zr_) / 2 + 0.005
LAMP_X = 6.07
def side_lights(A):
    """the side lights on the house's sides under the brim, red to port and green to starboard, each on its board"""
    if not Q: return
    for sg, m in ((1, C['lampR']), (-1, C['lampG'])): F.side_lantern(A, V((LAMP_X, sg * (WY + 0.068), lamp_z())), (1, 0, 0), (0, sg, 0), m, C['frame'], C['black'])


# ---------- on the roof: the mast with the radar's platform, the cargo boom over the hold, lights, aerials, the stack ----------
MX, RX = 4.95, 5.37                                             # the mast; the middle of the radar's platform before it
def white_z(): return wh_z()[3] + 2.68                          # the all-round light's lens on the masthead
BOOM = (2.83, 1.95)                                             # the cargo boom's head over the hold's hatch: its station, its height over the roof's underside
def wire(A, a, b, m=None, r=0.0028, sag=0.0, n=1):
    a, b = V(a), V(b); sweep(A, [a.lerp(b, k / n) - V((0, 0, sag * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)], r, m or C['steel'], 5 if n == 1 else 6)
def eye_plate(A, p, m, d):
    """a small plate screwed to the roof with an eye in it, its opening across d; returns the eye's middle"""
    p = V(p); up = V((0, 0, 1)); u = V((d.x, d.y, 0)).normalized(); w = up.cross(u); abox_ = [p + u * (0.026 * a) + w * (0.016 * b) + up * 0.0045 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; A.poly(abox_, m, up)
    for k in range(4): a, b = abox_[k], abox_[(k + 1) % 4]; A.poly([a, b, b - up * 0.0065, a - up * 0.0065], m, (a + b) / 2 - p - up * 0.0045)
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

def mast(A):
    hi = Q == 2; z = wh_z()[3]; g, s = C['galv'], C['steel']; zf = crown(MX, 0); up = V((0, 0, 1)); sg_ = 16 if hi else 5; M_ = lambda h, x=0.0, y=0.0: V((MX + x, y, z + h))
    if hi: lathe(A, (MX, 0, zf - 0.004), up, [(0, 0.115), (0.010, 0.115), (0.012, 0.060), (0.060, 0.046)], g, 20); [lathe(A, (MX + 0.088 * math.cos(a), 0.088 * math.sin(a), zf + 0.006), up, [(0, 0.010), (0.009, 0.010), (0.010, 0.006)], s, 6) for a in (0.5, 1.55, 2.6, 3.64, 4.69, 5.74)]
    sweep(A, [(MX, 0, zf), M_(1.80)], 0.042, g, sg_); sweep(A, [M_(1.79), M_(2.625)], 0.024, g, 12 if hi else 4)
    if Q: F.allround_lantern(A, (MX, 0, white_z()), C['lampW'], C['frame'])
    # the radar's platform on its two arms, a rim round it; the cross-tree with its struts
    if Q:
        abox(A, RX - 0.24, RX + 0.24, -0.24, 0.24, z + 0.962, z + 0.985, g) if not hi else rbox(A, RX - 0.24, RX + 0.24, -0.24, 0.24, z + 0.978, z + 0.988, g, 0.003)
        for y in (-0.16, 0.16):
            sweep(A, [M_(0.955, 0.0, y * 0.24), V((RX + 0.21, y, z + 0.955))], 0.016, g, 10 if hi else 3)
            if hi: sweep(A, [M_(0.60, 0.03, y * 0.2), V((RX + 0.08, y, z + 0.942))], 0.013, g, 9)
        sweep(A, [M_(1.75, 0, -0.50), M_(1.75, 0, 0.50)], 0.017, g, 10 if hi else 3)
    # three legs that hold the mast: one forward to starboard (the raft has its place to port), two aft to the roof's edges
    legs = [(M_(0.80), V((6.02, -0.68, 0))), (M_(1.30), V((4.55, -0.98, 0))), (M_(1.30), V((4.55, 0.98, 0)))]
    for a, b in legs if Q else ():
        b.z = crown(b.x, b.y); sweep(A, [a, b], 0.017, g, 10 if hi else 3)
        if hi: foot(A, b - up * 0.002, 0.050, g); d = (b - a).normalized(); lathe(A, a + d * 0.036, d, [(0, 0.030), (0.016, 0.028), (0.045, 0.018)], g, 12)
    # the cargo boom: a stout tube from the gooseneck on the mast up and aft over the hold, its head with the block, the topping lift, the winch on the mast
    a = M_(0.62, -0.062); h = V((BOOM[0], 0, z + BOOM[1])); d = (h - a).normalized()
    if Q: sweep(A, [a + d * 0.03, h], 0.031, C['alu'], 14 if hi else 4)
    if not hi: return
    for q in (0.58, 0.66): obb(A, M_(q, -0.052), (0.030, 0, 0), (0, 0.030, 0), (0, 0, 0.006), g, 0.002)
    lathe(A, M_(0.565, -0.066), up, [(0, 0.011), (0.110, 0.011), (0.114, 0.007)], s, 10); lathe(A, a + d * 0.010, d, [(0, 0.012), (0.015, 0.034), (0.055, 0.035), (0.060, 0.031)], g, 16)
    lathe(A, h - d * 0.030, d, [(0, 0.032), (0.004, 0.036), (0.040, 0.036), (0.048, 0.024), (0.050, 0.008)], g, 16); e = V((0, 1, 0)); w = d.cross(e).normalized(); w = w if w.z > 0 else -w
    for y in (-0.016, 0.016): obb(A, h + V((0, y, -0.060)) - d * 0.02, (0.030, 0, 0), (0, 0.003, 0), (0, 0, 0.045), g, 0.002)
    lathe(A, h + V((0, -0.011, -0.078)) - d * 0.02, e, [(0, 0.034), (0.004, 0.036), (0.009, 0.028), (0.013, 0.028), (0.018, 0.036), (0.022, 0.034)], s, 18)                                           # the sheave in the head
    lathe(A, M_(0.30, -0.105, -0.075), e, [(0, 0.060), (0.006, 0.060), (0.010, 0.030), (0.110, 0.030), (0.114, 0.060), (0.120, 0.060)], g, 20); lathe(A, M_(0.30, -0.105, -0.050), e, [(0.0, 0.030), (0.004, 0.044), (0.066, 0.044), (0.070, 0.030)], C['rope'], 18); obb(A, M_(0.30, -0.055, 0.0), (0.012, 0, 0), (0, 0.060, 0), (0, 0, 0.055), g, 0.003)
    sweep(A, bend([M_(0.30, -0.105, 0.045), M_(0.30, -0.105, 0.085), M_(0.41, -0.145, 0.085), M_(0.41, -0.145, 0.150)], 0.02, 3), 0.007, s, 8); lathe(A, M_(0.41, -0.145, 0.095), e, [(0, 0.009), (0.010, 0.014), (0.060, 0.014), (0.068, 0.008)], C['black'], 12)
    wire(A, M_(0.345, -0.105), a + d * 0.35 - w * 0.050, C['rope'], 0.0045); wire(A, a + d * 0.35 - w * 0.050, h - w * 0.050 - d * 0.03, C['rope'], 0.0045, 0.012, 6); obb(A, a + d * 0.35 - w * 0.040, d * 0.022, (0, 0.010, 0), w * 0.012, g, 0.003)
    k = h + V((-0.036, 0, -0.095)); wire(A, k, k - V((0, 0, 0.55)), C['rope'], 0.0045); q = k - V((0, 0, 0.55)); lathe(A, q, (0, 0, -1), [(0, 0.006), (0.010, 0.016), (0.045, 0.022), (0.070, 0.022), (0.085, 0.010)], C['iron'], 14)                      # the hook with its weight, hoisted clear of heads
    sweep(A, [q - V((0, 0, 0.080)), q - V((0, 0, 0.110))] + [q + V((0.026 * math.sin(t), 0, -0.140 + 0.026 * math.cos(t))) for t in [0.5 + 0.42 * j for j in range(11)]], 0.0055, s, 8); wire(A, q - V((0, 0, 0.10)), a + d * 0.55 - w * 0.035, C['green'], 0.004, 0.06, 8)     # tied in to the boom with a bit of green rope
    wire(A, h + w * 0.036, M_(2.30, -0.02), None, 0.0032); wire(A, h + w * 0.036 + e * 0.010, M_(1.72, -0.04, 0.02), None, 0.0032); clampring(A, h - d * 0.012, d, 0.036, s, 0.016)
    for y in (-1, 1):
        f_ = V((4.51, 0.85 * y, crown(4.51, 0.85))); t_ = h + V((0, 0.036 * y, 0)); q = eye_plate(A, f_, s, t_ - f_); dg = (t_ - q).normalized(); wire(A, t_, q, C['rope'], 0.0045)
        for k in range(3): sweep(A, [q + dg * (0.030 + 0.010 * k) + V((0, math.cos(t), 0)) * 0.0075 + dg.cross(V((0, 1, 0))) * (0.0075 * math.sin(t)) for t in [2 * math.pi * j / 7 for j in range(7)]], 0.0045, C['rope'], 4, closed=True)      # (the hitch)
        wire(A, q + dg * 0.030, V((q.x + 0.10, q.y - 0.05 * y, crown(q.x + 0.10, q.y) + 0.006)), C['rope'], 0.0045, 0.012, 3)      # and its short end                                               # its two guys down to the roof's after corners
    for y in (-1, 1): stay(A, V((4.70, 1.08 * y, crown(4.7, 1.08))), M_(2.32, 0, 0.02 * y), s, 0.10)
    stay(A, V((6.10, 0, crown(6.1, 0))), M_(2.32, 0.02), s, 0.05)
    clampring(A, M_(2.31), up, 0.024, g); clampring(A, M_(1.75), up, 0.042, g, 0.05); clampring(A, M_(0.95), up, 0.042, g, 0.06); clampring(A, M_(1.30), up, 0.042, g, 0.05)
    # what stands on the cross-tree: the GPS mushroom, the AIS whip, the radar reflector on the topmast; the deck lights on their bar abaft the mast
    F.gps(A, M_(1.76, 0, -0.46), C['white'], r=0.055, h=0.07, m_post=s); F.whip(A, M_(1.76, 0, 0.47), 1.05, C['white'], r0=0.011, r1=0.004, m_foot=s, seg=10); F.gps(A, M_(1.76, 0, 0.27), C['white'], r=0.040, h=0.05, m_post=s)
    lathe(A, M_(2.02, 0.062), up, [(0, 0.012), (0.006, 0.032), (0.33, 0.032), (0.336, 0.012)], C['white'], 16); [clampring(A, M_(q, 0.030), up, 0.030, s, 0.012) for q in (2.10, 2.28)]
    sweep(A, [M_(1.02, -0.05, -0.36), M_(1.02, -0.05, 0.36)], 0.014, g, 10)
    for y in (-0.31, 0.31): flood(A, M_(1.085, -0.075, y), (-1, 0.0, -0.8), C, w=0.095, h=0.045, dep=0.032); obb(A, M_(1.04, -0.062, y), (0.012, 0, 0), (0, 0.020, 0), (0, 0, 0.018), s, 0.002)
    # the cables down the mast, strapped to it, into the gland on the roof
    for i, y in enumerate((-0.012, 0.004, 0.019)): sweep(A, [M_(1.74, 0.0465, y), M_(1.0, 0.0475, y), M_(0.32, 0.0475, y)] + ([V((MX + 0.075, y, crown(MX, 0) + 0.030)), V((MX + 0.135, y * 0.6, crown(MX, 0) + 0.030)), V((MX + 0.150, y * 0.5, crown(MX, 0)))]), 0.0065, C['black'], 7)
    for q in (0.42, 0.72, 1.12, 1.44, 1.66): clampring(A, M_(q, 0.004), up, 0.0475, C['black'], 0.010)
    lathe(A, V((MX + 0.150, 0, crown(MX, 0) - 0.004)), up, [(0, 0.034), (0.014, 0.032), (0.030, 0.018)], C['black'], 14)

def on_roof(A):
    """the searchlight on its yoke, the horn, the low rails down the roof's edges, the boat hook, the VHF whip, the satellite compass, the dry stack
    with its guard and its rain flap, the stove's little flue"""
    hi = Q == 2; s, g = C['steel'], C['galv']; up = V((0, 0, 1)); z = wh_z()[3]; X, Y = STACK; zc = crown(X, Y); ztop = z + 1.56
    if not hi:
        sweep(A, [(X, Y, zc - 0.01), (X, Y, ztop - 0.03)], 0.060, C['iron'], 7 if Q else 4)
        if Q:
            c = V((6.16, -0.26, crown(6.16, 0.26) + 0.21)); lathe(A, c - V((0.07, 0, 0)), (1, 0, 0), [(0, 0.09), (0.16, 0.115)], C['cream'], 8)
            for sg in (1, -1): sweep(A, [(4.62, sg * 1.09, crown(4.6, 1.09)), (4.70, sg * 1.09, crown(4.7, 1.09) + 0.12), (5.90, sg * 1.09, crown(5.9, 1.09) + 0.12), (5.98, sg * 1.09, crown(5.9, 1.09))], 0.013, g, 3)
        return
    # the stack: a deck ring, the lagged pipe with its perforated guard, the bare pipe's end cut aslant with the flap on it
    lathe(A, (X, Y, zc - 0.004), up, [(0, 0.120), (0.008, 0.118), (0.014, 0.090), (0.055, 0.086)], C['iron'], 24); lathe(A, (X, Y, zc + 0.05), up, [(0, 0.050), (0.0, 0.078), (0.004, 0.081), (0.78, 0.081), (0.784, 0.078), (0.786, 0.050)], s, 24)
    for r in range(9):
        for k in range(11): a = 2 * math.pi * (k + 0.5 * (r % 2)) / 11; e = V((math.cos(a), math.sin(a), 0)); q = V((X, Y, zc + 0.12 + 0.078 * r)) + e * 0.0815; sd = V((-e.y, e.x, 0)); A.poly([q + sd * (0.0075 * math.cos(t)) + up * (0.020 * math.sin(t)) for t in [2 * math.pi * j / 6 for j in range(6)]], C['dark'], e)
    lathe(A, (X, Y, zc + 0.82), up, [(0, 0.050), (ztop - zc - 0.82 - 0.015, 0.050), (ztop - zc - 0.82 - 0.012, 0.0535), (ztop - zc - 0.82, 0.0535), (ztop - zc - 0.82, 0.046), (ztop - zc - 0.90, 0.044)], C['iron'], 22, caps=False); lathe(A, (X, Y, ztop - 0.075), up, [(0, 0.0445), (0.0005, 0.001)], C['black'], 16, caps=False)
    c = V((X + 0.060, Y, ztop + 0.006)); f = V((-0.80, 0, 0.60)); w = V((0, 1, 0)); obb(A, c, w * 0.030, (0.010, 0, 0), up * 0.010, C['iron'], 0.003); q = c + f * 0.060; n = w.cross(f); A.poly([q + f * (0.058 * math.cos(t)) + w * (0.058 * math.sin(t)) + n * 0.002 for t in [2 * math.pi * j / 20 for j in range(20)]], C['iron'], n); A.poly([q + f * (0.058 * math.cos(t)) + w * (0.058 * math.sin(t)) - n * 0.002 for t in [2 * math.pi * j / 20 for j in range(20)]], C['iron'], -n); F.atorus(A, q, n, 0.058, 0.0024, lambda a: C['iron'], seg=20, rseg=4)
    obb(A, c - f * 0.03 + V((0.012, 0, -0.012)), f * 0.026, w * 0.012, n * 0.010, C['iron'], 0.003)
    for h_, sg in ((0.30, -1), (0.66, 1)): clampring(A, (X, Y, zc + h_), up, 0.081, s, 0.022)
    # the searchlight: a big cream-coloured drum on its fork (photo 01), its glass and the ribs over it, the handle through the roof
    c = V((6.16, -0.26, crown(6.16, 0.26))); lathe(A, c - up * 0.003, up, [(0, 0.065), (0.010, 0.064), (0.016, 0.034), (0.085, 0.030), (0.090, 0.040), (0.105, 0.040)], C['frame'], 18); hc = c + up * 0.262; d = V((1, 0, -0.06)).normalized(); y_ = V((0, 1, 0)); t_ = d.cross(y_).normalized(); t_ = t_ if t_.z > 0 else -t_
    lathe(A, hc, d, [(-0.135, 0.020), (-0.128, 0.060), (-0.105, 0.088), (-0.060, 0.104), (0.0, 0.114), (0.055, 0.118), (0.060, 0.127), (0.088, 0.127), (0.092, 0.118), (0.082, 0.114)], C['cream'], 26, caps=False); lathe(A, hc + d * 0.080, d, [(0.0, 0.115), (0.010, 0.080), (0.014, 0.002)], C['lens'], 26, caps=False); lathe(A, hc - d * 0.135, -d, [(0, 0.020), (0.004, 0.018), (0.006, 0.0005)], C['cream'], 14, caps=False)
    for k in (-0.075, -0.026, 0.026, 0.075): l = math.sqrt(0.116 ** 2 - k * k); sweep(A, [hc + d * 0.094 + t_ * k - y_ * l, hc + d * 0.0965 + t_ * k + y_ * l], 0.0032, C['cream'], 6)
    for k in range(6): a = 2 * math.pi * k / 6 + 0.3; obb(A, hc + d * 0.074 + (y_ * math.cos(a) + t_ * math.sin(a)) * 0.130, d * 0.012, (y_ * -math.sin(a) + t_ * math.cos(a)) * 0.007, (y_ * math.cos(a) + t_ * math.sin(a)) * 0.007, s, 0.002)
    P_ = [c + up * 0.105 + y_ * (0.142 * math.sin(a)) + up * (0.157 - 0.142 * math.cos(a)) for a in [math.pi / 2 * (j / 7) for j in range(-7, 8)]]; sweep(A, P_, 0.010, C['cream'], prof=[(-0.016, -0.004), (0.016, -0.004), (0.016, 0.004), (-0.016, 0.004)], up=(1, 0, 0))
    for sg in (1, -1): lathe(A, hc + y_ * (sg * 0.106), y_ * sg, [(0, 0.022), (0.030, 0.018), (0.044, 0.026), (0.054, 0.024), (0.056, 0.010)], C['frame'], 12)
    # the horn, two trumpets on one foot; the satellite compass forward to port of it; the VHF's long whip on the starboard side
    q = V((6.10, -0.80, crown(6.1, 0.80))); obb(A, q + up * 0.030, (0.030, 0, 0), (0, 0.055, 0), up * 0.034, s, 0.006)
    for y, l in ((-0.030, 0.30), (0.030, 0.24)): horn(A, q + V((-0.02, y, 0.066)), l, C['chrome'])
    q = V((5.32, -0.72, crown(5.32, 0.72))); lathe(A, q, up, [(-0.003, 0.050), (0.006, 0.050), (0.010, 0.018), (0.10, 0.018)], s, 14); rr_ = lambda gg, h_: [q + V((a, b, h_)) for a, b in rr(0, 0, 0.13 - gg, 0.38 - gg, 0.055, 5)]; F.loft(A, [rr_(0.030, 0.095), rr_(0.006, 0.100), rr_(0.0, 0.115), rr_(0.008, 0.138), rr_(0.040, 0.150)], lambda i: C['white'], cap0=True, cap1=True)
    q = V((4.86, -0.90, crown(4.86, 0.90))); F.whip(A, q - up * 0.01, 2.35, C['white'], r0=0.014, r1=0.005, m_foot=s, seg=12); lathe(A, q - up * 0.003, up, [(0, 0.045), (0.008, 0.044), (0.012, 0.024), (0.10, 0.022), (0.104, 0.015)], s, 16)
    # the rails; the boat hook in its clips on the starboard one
    for sg in (1, -1):
        y = sg * 1.09; zz = lambda x: crown(x, 1.09); P_ = [(4.60, y, zz(4.6)), (4.60, y, zz(4.6) + 0.135), (5.92, y, zz(5.9) + 0.135), (5.92, y, zz(5.9))]; sweep(A, bend(P_, 0.07, 5), 0.0125, g, 10)
        for x in (5.04, 5.48): sweep(A, [(x, y, zz(x)), (x, y, zz(x) + 0.135)], 0.0105, g, 8)
        for x in (4.60, 5.04, 5.48, 5.92): foot(A, (x, y, zz(x)), 0.030, g)
    y = -1.09 - 0.034; zz = crown(5, 1.09) + 0.135; sweep(A, [(4.30, y, zz), (6.02, y, zz)], 0.0145, C['wood'], 10)
    for x in (4.70, 5.80): sweep(A, bend([(x, -1.09, zz + 0.012), (x, y - 0.019, zz + 0.019), (x, y - 0.019, zz - 0.019), (x, -1.09, zz - 0.012)], 0.015, 3), 0.004, C['black'], 6)
    e = V((6.02, y, zz)); lathe(A, e - V((0.05, 0, 0)), (1, 0, 0), [(0, 0.0155), (0.055, 0.0165), (0.075, 0.010), (0.12, 0.005), (0.128, 0.002)], s, 12); sweep(A, bend([e + V((0.02, 0, -0.006)), e + V((0.055, 0, -0.045)), e + V((0.010, 0, -0.075)), e + V((-0.030, 0, -0.060))], 0.03, 4), 0.0055, s, 8)
    # the diesel stove's flue with its hat, on the after corner to port
    q = V((5.05, 0.98, crown(5.05, 0.98))); lathe(A, q - up * 0.004, up, [(0, 0.062), (0.008, 0.060), (0.020, 0.040), (0.030, 0.032), (0.24, 0.032)], s, 18); lathe(A, q + up * 0.255, up, [(-0.012, 0.058), (0.0, 0.060), (0.004, 0.058), (0.034, 0.010), (0.036, 0.0005)], s, 18, caps=False); lathe(A, q + up * 0.2435, up, [(0.0, 0.0005), (0.0, 0.057)], s, 18, caps=False); lathe(A, q + up * 0.2405, up, [(0, 0.030), (0.0005, 0.001)], C['black'], 14, caps=False)
    for k in range(3): a = 2.1 * k; sweep(A, [q + V((0.034 * math.cos(a), 0.034 * math.sin(a), 0.205)), q + V((0.038 * math.cos(a), 0.038 * math.sin(a), 0.250))], 0.0028, s, 5)


# ---------- the dirt: where water, rubber, soot, fish and rust leave their marks (skitt.py) ----------
def dirt():
    """the runs and the stains, as on the four boats' photographs: black from the rubber fender down the topsides, brown from the freeing slots and the
    ladder's fastenings, blood where the gear comes in and where the fish are gutted, the wet exhaust's soot, salt and grime from the drains, the
    anchor's mud on the bow, the brown and green line at the water; on the house from the windows' rubber and off the brim; inside on the bulwark
    and the deck. Nothing on the name, the mark or the call sign"""
    D = Skitt('dirt', wear, Q == 2, 0.076); H_, W_, B_, K_ = C['hull'], C['white'], C['band'], C['deck']; bt = lambda x: paint_line(x, Z_BT); at_ = lambda x: paint_line(x, Z_AF); fd = lambda x: zs(x) - FEND[0] - 0.012
    mk = lambda p: C['af'] if p.z < at_(p.x) else C['boot'] if p.z < bt(p.x) else H_
    def on(sg):
        """the outside at x, z: the moulding under the ribbon with it (off)"""
        return lambda x, z, o: skin(min(max(x, 0.004), stem_x(z) - 0.035), z, sg, o)
    kn = lambda x: [z_kn(x) + 0.0046, z_kn(x) - 0.0004]; fl = lambda x: bt(x) + 0.004
    for sg in (1, -1):
        at = on(sg); e = 11.0 if sg > 0 else 0.0
        # (most where she lies against the quay and the work goes over the side; few on the bow, where nothing over them lets go of anything)
        D.fringe(at, 0.20, 6.1, fd, 5.0, 0.52, 'svart', 0.44, H_, 1 + e, 0.0065, (), -0.04, cuts=kn, floor=fl); D.fringe(at, 6.1, 8.95, fd, 2.2, 0.40, 'svart', 0.38, H_, 14 + e, 0.0060, (), -0.04, cuts=kn, floor=fl)
        D.fringe(at, 3.3, 6.6, lambda x: z_kn(x) - 0.004, 1.8, 0.20, 'grums', 0.34, H_, 2 + e, 0.0065, (), -0.03, floor=fl)
        w0 = lambda x: bt(x) + 0.0015; rise = lambda x: 0.028 + 0.085 * ss(6.0, 8.6, x) + 0.028 * ss(1.2, 0.1, x)
        D.tide(at, 0.02, 8.78, w0, rise, 'te', 0.58, H_, 4 + e); D.tide(at, 0.02, 6.4, w0, lambda x: 0.026, 'groent', 0.55, H_, 5 + e)
        for i, (x, l, k) in enumerate(((9.12, 0.62, 0.50), (9.03, 0.36, 0.42), (9.17, 0.30, 0.40))): D.run(at, x, zs(x) - 0.70, l, 0.014, 'rust' if i == 0 else 'grums', k, H_, 50 + i + e, -0.05, cuts=kn(x))    # what the chain and the anchor bring up
        # out of the freeing slots over the band, on under the fender down the side: fish water and grime, most where the work is
        for i, x0 in enumerate(SLOTS):
            z = zs(x0) - SLOT[2] - 0.004
            for j in range(4 if i < 2 else 2):
                x = x0 + SLOT[0] * (hsh(i * 3.1 + j * 1.7 + e) - 0.5) * 0.8; kd = 'blod' if (sg < 0 and i < 2 and j % 2 == 0) else 'grums'; D.run(at, x, z, 0.035, 0.010, kd, 0.60, B_, 70 + i * 5 + j + e, fork=False)
                l = 0.16 + 0.42 * hsh(i * 7.3 + j * 2.9 + e) ** 1.3; D.run(at, x, fd(x), l, 0.010 + 0.007 * hsh(j + e), kd, 0.66, H_, 90 + i * 5 + j + e, -0.03, 0.25 if j == 0 else 0.0, kn(x), floor=fl(x))
        # rust and grime that weep from under the band's lower screws
        for i in range(9):
            x = 0.7 + 7.6 * hsh(i * 2.7 + e); D.run(at, x, fd(x), 0.10 + 0.20 * hsh(i * 1.3 + e), 0.0045, 'rust', 0.46, H_, 130 + i + e, -0.02, cuts=kn(x), floor=fl(x))
    P_, R_ = on(1), on(-1)
    # the fish: under the gutting table over the starboard side, and where the line and the nets come in at the hauler
    for a, b, k, q, n in ((GUT[0] - 0.05, GUT[1] + 0.05, 0.80, 60, 12), (3.38, 4.12, 0.66, 80, 10)):
        for i in range(n):
            x = a + (b - a) * (i + hsh(i * 1.7 + q)) / n; kd = 'blod' if i % 3 else 'grums'; u = 0.10 + 0.55 * hsh(i * 5.1 + q) ** 1.5; w = 0.008 + 0.008 * hsh(i + q)
            D.run(R_, x, zs(x) - 0.090, 0.28, w, kd, k * (0.45 + 0.45 * hsh(i * 3 + q)), W_, q + i, 0.0); D.run(R_, x, fd(x), u, w, kd, k * (0.6 + 0.4 * hsh(i * 3 + q)), H_, q + 20 + i, -0.02, cuts=kn(x), floor=fl(x))
    # the outlets in the sides, each with its salt rim to the water; the wet exhaust with its soot aft and down
    for i, (x, sg, h, r) in enumerate(OUTS):
        z = WLE + h - r - 0.014; D.outlet(on(sg), x, z, z - WL + 0.02, 0.014, 'grums' if i == 0 else 'te', 0.62, mk, 3 + i, -0.02, [bt(x), at_(x)] + kn(x), WL)
    x, sg, h = EXH_W; z = WLE + h; D.outlet(on(sg), x, z - 0.071, 0.17, 0.036, 'svart', 0.66, mk, 26, -0.05, [bt(x), at_(x)] + kn(x), WL + 0.01, 0.2)
    for i, (dx, l, w) in enumerate(((-0.088, 0.13, 0.026), (0.085, 0.10, 0.020), (-0.13, 0.09, 0.020))): D.run(on(sg), x + dx, z + 0.03, l, w, 'svart', 0.42, mk, 61 + i, -0.03, cuts=[bt(x)] + kn(x))
    # the stern, followed by the half-breadth: black from the fender, brown from the ladder's fastenings and the cap's screws
    S_ = lambda y, z, o: skin(max(0.004, stern_x(y, z)), z, 1 if y > 0 else -1, o)
    for sg in (1, -1):
        D.fringe(S_, *((0.03, 1.02) if sg > 0 else (-1.02, -0.03)), lambda y: fd(0.05), 6, 0.40, 'svart', 0.44, H_, 93 + sg, 0.0065, (), 0.0, floor=lambda y: bt(0.0) + 0.02)
        D.tide(S_, *((0.02, 1.05) if sg > 0 else (-1.05, -0.02)), lambda y: bt(0.05) + 0.0015, lambda y: 0.050, 'te', 0.58, H_, 97 + sg)
        for i, y in enumerate((0.72, 0.83, 0.97, 1.08)): D.run(S_, sg * y, zs(0.1) - 0.09, 0.30, 0.007, ('grums', 'rust')[i % 2], 0.42, W_, 101 + i + sg, 0.0)
    for i, y in enumerate((LAD - 0.19, LAD + 0.19)):
        D.run(S_, y, zs(0.1) - 0.325, 0.075, 0.008, 'rust', 0.70, W_, 111 + i, fork=False); D.run(S_, y, WL + 0.315, 0.20, 0.009, 'rust', 0.62, mk, 113 + i, cuts=[bt(0.0), at_(0.0)])
    # the house: black from the corners of the windows' rubber, off the hand rail's feet, brown under the control box and the louvre
    z0, zs_, zh_, zr_ = wh_z(); zf = lambda x: z_deck(x) if x <= X_ST0 else zs(x) - 0.325 if x < X_ST1 else zs(x) - 0.055
    for sg in (1, -1):
        T = lambda x, z, o, sg=sg: (V((x, sg * (WY + o), z)), V((0, sg, 0))); e = 7.0 * sg
        for i, x in enumerate((4.70, 4.80, 5.02, 5.11, 5.40, 5.55, 5.82, 5.98)): D.run(T, x, zs_ - 0.052, 0.16 + 0.34 * hsh(i * 1.9 + e), 0.0075, 'svart', 0.44, W_, 30 + i + e, floor=zf(x) + 0.02)
        for i, x in enumerate((4.56, 5.02, 5.49, 5.95)): D.run(T, x, zs_ - 0.168, 0.10 + 0.14 * hsh(i * 2.2 + e), 0.0055, 'rust', 0.42, W_, 40 + i + e, floor=zf(x) + 0.02)
        D.tide(T, WX0 + RC + 0.01, X_ST0 - 0.02, lambda x: z_deck(x) + 0.013, lambda x: 0.055, 'grums', 0.46, W_, 45 + e); D.tide(T, X_ST1 + 0.02, 6.05, lambda x: zf(x) + 0.013, lambda x: 0.040, 'grums', 0.42, W_, 46 + e)
    X_ = lambda y, z, o: (V((WX0 - o, y, z)), V((-1, 0, 0))); fl_ = z_deck(WX0) + 0.02
    for i, (y, z, l, kd, k) in enumerate(((-1.06, z0 + 1.32, 0.10, 'svart', 0.4), (-0.98, z0 + 1.31, 0.44, 'svart', 0.44), (-0.60, z0 + 1.31, 0.30, 'svart', 0.42), (0.58, z0 + 1.31, 0.52, 'svart', 0.44), (1.02, z0 + 1.31, 0.36, 'svart', 0.42), (1.10, z0 + 1.31, 0.22, 'svart', 0.4), (-1.19, z0 + 1.05, 0.40, 'rust', 0.5),
                                       (-1.08, z0 + 1.05, 0.30, 'grums', 0.45), (-0.74, z0 + 0.475, 0.14, 'grums', 0.5), (-0.55, z0 + 0.475, 0.12, 'grums', 0.5), (0.56, z0 + 0.565, 0.18, 'grums', 0.4))): D.run(X_, y, z, l, 0.0075, kd, k, W_, 140 + i, floor=fl_)
    for a, b in ((-WY + RC + 0.01, -DOOR_W - 0.06), (DOOR_W + 0.06, WY - RC - 0.01)): D.tide(X_, a, b, lambda y: z_deck(WX0) + 0.013, lambda y: 0.075, 'grums' if a > 0 else 'blod', 0.46, W_, 160 + a)
    # the dry exhaust's soot on the roof round the stack's foot, inside the gutter at the after edge (4.46)
    U_ = lambda x, y, o: (V((max(x, 4.468), y, crown(max(x, 4.468), y) + o)), V((0, 0, 1)))
    for i, (dx, dy, r, k, sx, sy) in enumerate(((0.05, 0.0, 0.165, 0.46, 1.0, 1.15), (0.00, -0.12, 0.12, 0.34, 0.9, 1.1), (0.02, 0.12, 0.11, 0.30, 0.9, 1.0), (0.17, 0.03, 0.10, 0.22, 1.2, 0.9))): D.patch(U_, STACK[0] + dx, STACK[1] + dy, r, 'svart', k, W_, 181 + i, sx, sy, 11)
    # off the brim's upper edge down its red face: the roof's rain takes the grime with it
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
                for sg in (1, -1): D.fringe(face_at('y', sg), 4.42, 5.95, zr_ + BRIM_H - 0.030, 9, 0.50, 'grums', 0.66, B_, 171 + sg, 0.0065, (), 0.0, floor=zr_ + 0.02)
                D.fringe(face_at('x', -1), -1.1, 1.1, zr_ + BRIM_H - 0.030, 9, 0.50, 'grums', 0.66, B_, 175, 0.0065, (), 0.0, floor=zr_ + 0.02); [D.fringe(face_at('x', 1), *sorted((sg * (NAME_W + 0.04), sg * 0.98)), zr_ + BRIM_H - 0.030, 9, 0.45, 'grums', 0.62, B_, 176 + sg, 0.006, (), 0.0, floor=zr_ + 0.02) for sg in (1, -1)]      # (none over the name)
    if Q < 2: return D.done()
    # inside the bulwark: grime from the cap down to the shelf and from the shelf to the deck, blood at the table, the tub and the hauler
    for sg in (1, -1):
        def I_(x, z, o, sg=sg):
            u = zs(x) - z; d = interp(WALL, min(max(u, WALL[0][0]), WALL[-1][0])); p = inn(x, u, d + o); q = inn(x + 0.02, u, d); t = V((q.x - p.x, q.y - p.y, 0)); n = V((t.y, -t.x, 0)).normalized(); n = n if n.y < 0 else -n; return V((p.x, sg * p.y, p.z)), V((n.x, sg * n.y, 0))
        sh = [0.240, 0.252, 0.262, 0.275, 0.330, 0.430]; cz = lambda x: [zs(x) - q for q in sh]; e = 5.0 * sg; slot = lambda x: any(abs(x - q) < SLOT[0] / 2 + 0.03 for q in SLOTS); lo = lambda x: zs(x) - SLOT[1] + 0.006 if slot(x) else z_deck(x) + 0.052      # (a run stops over a freeing slot, not across it)
        D.fringe(I_, 0.75, 4.55, lambda x: zs(x) - 0.133, 3, 0.40, 'grums', 0.40, W_, 200 + e, 0.0065, (), 0.0, cz, lo)
        for a, b, k, n in ((0.98, 1.80, 0.62, 9), (1.95, 2.80, 0.55, 6), (3.30, 4.20, 0.58, 9)) if sg < 0 else ((2.45, 3.10, 0.34, 4),):
            for i in range(n): x = a + (b - a) * (i + hsh(i * 2.3 + a)) / n; D.run(I_, x, zs(x) - 0.133 - 0.06 * hsh(i + a), 0.10 + 0.26 * hsh(i * 3.7 + a), 0.008 + 0.007 * hsh(i * 1.1 + a), 'blod', k, W_, 210 + i + a, 0.0, cuts=cz(x), floor=lo(x))
        for a, b in zip([0.75] + [q + SLOT[0] / 2 + 0.02 for q in SLOTS], [q - SLOT[0] / 2 - 0.02 for q in SLOTS] + [4.60]): D.tide(I_, a, b, lambda x: z_deck(x) + 0.052, lambda x: 0.045, 'grums', 0.46, W_, 230 + e + a)
    # on the cap and on the deck: blood and slime where the fish lie, long scuffs where the boxes are dragged to the hatch, rust round the bitts
    cap_ = lambda u, v, o: (V((u, v, cap_at(u, -1 if v < 0 else 1).z + o)), V((0, 0, 1)))
    for i, (x, sg, r, k) in enumerate(((3.50, -1, 0.030, 0.5), (3.68, -1, 0.034, 0.55), (3.86, -1, 0.028, 0.5), (4.05, -1, 0.032, 0.45), (2.60, -1, 0.030, 0.4), (2.85, 1, 0.028, 0.35), (0.86, -1, 0.030, 0.5))): D.patch(cap_, x, sg * (gunwale_y(x) - 0.002), r, 'blod' if i != 5 else 'grums', k, W_, i * 2.7, 1.6, 0.6)
    dk = lambda u, v, o: (V((u, v, z_deck(u) + 0.0015 + o)), V((0, 0, 1)))
    for i in range(26):
        q = hsh(i * 2.1); a, b, y0, y1 = ((1.05, 1.80, -1.25, -0.55), (2.0, 2.3, -1.2, -0.62), (3.35, 4.20, -1.25, -0.55), (3.35, 4.0, -0.4, 0.5))[i % 4]; x = lerp(a, b, q); y = lerp(y0, y1, hsh(i * 4.3)); D.patch(dk, x, y, 0.016 + 0.040 * hsh(i * 1.3) ** 2, 'blod' if i % 5 else 'salt', 0.62 if i % 5 else 0.40, K_, i * 1.9, 1.2, 0.9)
    for i in range(10): x = 0.55 + 3.6 * hsh(i * 3.9); sg = 1 if i % 2 else -1; D.patch(dk, x, sg * (ybw(x) - 0.10 - 0.12 * hsh(i)), 0.06 + 0.05 * hsh(i * 2.2), 'grums', 0.40, K_, 50 + i, 1.9, 0.5)
    fk = lambda u, v, o: (V((u, v, rdeck(u, abs(v)) + 0.0015 + o)), V((0, 0, 1)))
    for i, (x, y, r, kd) in enumerate(((8.62, -0.30, 0.055, 'rust'), (8.78, 0.02, 0.060, 'rust'), (8.40, 0.22, 0.040, 'rust'), (8.95, -0.10, 0.050, 'te'), (8.05, 0.42, 0.035, 'rust'), (8.05, -0.42, 0.035, 'rust'))): D.patch(fk, x, y, r, kd, 0.52, K_, 80 + i, 1.5, 0.9)
    return D.done()


# ---------- under water: the bronze shoe, the rudder, the screw in its aperture, the bilge keels, the anodes ----------
RX_ = 0.46; PROP = (0.88, 0.0, 0.60); PR = 0.27                 # the rudder's stock, the propeller, its radius
def under(x, y):
    """the bottom's height at x and the half-breadth y"""
    z0 = zr(x); return next((z0 + 0.25 * k / 60 for k in range(240) if y_at(x, z0 + 0.25 * k / 60) >= abs(y)), z0)
def underwater(U):
    hi = Q == 2; pr, s = C['prop'], C['steel']; px, py, pz = PROP; up = V((0, 0, 1)); x0, x1 = RX_ - 0.09, X_KA + 0.18
    F.foil_rudder(U, (RX_, 0.0), 0.08, 1.2, 0.46, C['af'], thick=0.13, top=lambda x: zr(max(x, 0.0)) - 0.035, n=10 if hi else 4, rows=5 if hi else 1)
    if hi: rbox(U, x0, x1, -0.040, 0.040, -0.008, 0.045, pr, 0.009)
    else: abox(U, x0, x1, -0.040, 0.040, -0.008, 0.045, pr)
    F.propeller(U, PROP, (1, 0, 0), PR, pr, n=3, hub=0.20, pitch=0.80, skew=0.30, cpp=False, fine=hi)
    sweep(U, [(px + 0.07, 0, pz), (X_KA + 0.06, 0, pz)], 0.020, s, 12 if hi else 4)
    if not hi: return
    lathe(U, (RX_, 0, 0.043), up, [(0, 0.020), (0.037, 0.020)], pr, 10); sweep(U, [(RX_ - 0.035, 0, 0.075), (RX_ - 0.035, 0, zr(RX_) + 0.06)], 0.028, s, 12); lathe(U, (RX_ - 0.035, 0, zr(RX_) - 0.045), up, [(0, 0.050), (0.008, 0.056), (0.06, 0.056)], pr, 16)
    lathe(U, (X_KA + 0.05, 0, pz), (-1, 0, 0), [(0, 0.060), (0.05, 0.056), (0.080, 0.046), (0.086, 0.028)], pr, 18); lathe(U, (px + 0.19, 0, pz), (-1, 0, 0), [(0, 0.028), (0.008, 0.046), (0.052, 0.046), (0.060, 0.028)], C['anode'], 16)
    for sg in (1, -1):
        F.anode(U, (1.80, sg * (wk(1.80) + 0.004), 0.35), (0, sg, 0), (1, 0, 0), C['anode'], L=0.26, w=0.08, t=0.03, m_strap=s); F.anode(U, (RX_ - 0.20, sg * 0.030, 0.62), (0, sg, 0), (0, 0, 1), C['anode'], L=0.20, w=0.07, t=0.024, m_strap=s)
        # the bilge keel: a low fin along the turn of the bilge, that slows her roll (it lies in under the hull's own breadth)
        R = []
        for k in range(15):
            t = k / 14; x = lerp(2.7, 5.7, t); z = under(x, 1.02 - 0.10 * abs(2 * t - 1) ** 2); p, n = skin(x, z, sg); h = 0.085 * math.sin(math.pi * min(1.0, max(0.0, t * 0.96 + 0.02))) ** 0.35; w = V((1, 0, 0)).cross(n).normalized() * 0.008; R.append([p + w - n * 0.012, p + n * h + w * 0.6, p + n * h - w * 0.6, p - w - n * 0.012])
        for a, b in zip(R, R[1:]):
            for j in range(3): c = (a[j] + a[j + 1] + b[j] + b[j + 1]) / 4; m = (a[0] + a[3] + b[0] + b[3]) / 4; hm = (a[1] + a[2] + b[1] + b[2]) / 4; U.poly([a[j], b[j], b[j + 1], a[j + 1]], C['af'], (hm - m) if j == 1 else c - (m + hm) / 2)
        for e, o in ((R[0], -1), (R[-1], 1)): U.poly(e, C['af'], (o, 0, 0))
    zt = under(3.6, -0.35); lathe(U, (3.6, -0.35, zt + 0.02), (0, 0, -1), [(0, 0.050), (0.042, 0.050), (0.052, 0.040)], C['dark'], 18)                         # the sounder's transducer
    zi = under(3.0, 0.30); obb(U, (3.0, 0.30, zi), (0.08, 0, 0), (0, 0.062, 0), (0, 0.004, 0.012), pr, 0.004); [obox(U, (3.0, 0.30 + 0.022 * k, zi - 0.0122), (0.062, 0, 0), (0, 0.005, 0), (0, 0, 0.0008), C['black']) for k in range(-2, 3)]     # the water intake's grille


# ---------- the whole boat ----------
def build(fine=True):
    """the solids and the glass: 2 (or True) near, 1 the middle version, 0 (or False) far"""
    global Q
    Q = 2 if fine is True else int(fine); hi = Q == 2; M = Mesh('hull'); hull_shell(M); paint_lines(M, (Z_AF, Z_BT), (C['af'], C['boot'], C['hull']), SLB, XM)
    nose_paint(M)
    if hi: under_plates(M)
    hull = M.done(30, True)
    if hi: cut_holes(hull, cutters())
    tint_paint(hull, wear); A = Sheet('fit', wear); G = Sheet('glass', wear)
    for part in (rubber, hull_fittings, deck_fittings, side_lights, mast, on_roof, underwater): part(A)
    for part in (wheelhouse, back_door, helm, room): part(A, G)
    out = [hull, A.done(35)] + ([dirt()] if Q else []); g = G.done(35)
    return [o for o in out if o], [g] if g else [box('noglass', 0, 0.01, 0, 0.01, -50, -49.99, C['glass'])]

def middle():
    s, g = build(1)
    for o in g: bpy.data.objects.remove(o, do_unlink=True)
    return s


# the empty boat's waterline is the game's sea (OB7, valg 18 A in docs/planer/om-bord.md: disp is the empty boat); the form is drawn to WL 1.35, loaded
def to_game(p): return (-p[1], p[2] - WLE, -(p[0] - XM))
def to_game_n(n): return (-n[1], n[2], -n[0])

def name_strips(G):
    """where the name and the home port are written: across the round stern on the white over the band, from port to starboard as it is read from
    astern (no name on the bows, Jonas 04.11.2026; the game finds the same place itself, vessel3d.js transom)"""
    ys = [STERN[0] * (1 - 2 * k / 12) for k in range(13)]; rows = []
    for u in (STERN[2], STERN[1]):
        z = zs(0.0) - u; rows.append([G(*skin(max(0.004, stern_x(y, z)) if abs(y) > 0.02 else 0.0, z, 1 if y >= 0 else -1, 0.006)[0]) for y in ys])
    return [rows]

NAME_W = 0.66                # the name on the brim over the front windows: half its strip's width
def name_house(G, off=0.010):
    """the boat's name on the brim's red face over the front windows, following its curve, as the fishermen paint it (Jonas 11.11.2026 of the
    breisjark: «Navnet på båten skal bare være over styrhusvinduet på bremen og på akterspeilet»; the game's own search took the narrow white
    band under the brim, among the wipers' motors): [bottom row, top row] from starboard, the reader stands ahead (vessel3d.js houseFront)"""
    _, _, _, zr_ = wh_z(); top = [(x + lean(x, zr_), y) for x, y in PLAN]; lo, hi = (BRIM_O - 0.004, zr_ + 0.005), (BRIM_O * 0.32, zr_ + BRIM_H - 0.030)
    def row(t):
        P = round_plan(offset_poly(top, lerp(lo[0], hi[0], t)), [max(0.02, r + lerp(lo[0], hi[0], t)) for r in BRIM_R], 5); z = lerp(lo[1], hi[1], t)
        at = lambda y: max(lerp(a[0], b[0], (y - a[1]) / (b[1] - a[1])) for a, b in zip(P, P[1:] + P[:1]) if min(a[1], b[1]) <= y <= max(a[1], b[1]) and abs(a[1] - b[1]) > 1e-9)
        return [G(at(y) + off, y, z) for y in (NAME_W * (2 * k / 12 - 1) for k in range(13))]
    return [row(0.07), row(0.93)]

def kit_places(G):
    """the places where the game sets the deck kit (nothing that can be bought is modelled in, only its place, 19.10.2026): the liferaft in its
    cradle on the wheelhouse roof to port, the ring buoys on the house's after wall on each side (the first, with its light and line, to port),
    the radome on the mast's platform, the net tub and the line tubs aft, the freight on the hold's lid and the aft deck; the setter over the
    middle of the stern"""
    r = lambda a: round(a, 3); z0, _, _, zr_ = wh_z(); zl = z_deck(HC) + 0.225
    return {'raft': [G(WX0 + 1.45, 0.62, zr_ + BRIM_H + 0.12) + [r(math.pi / 2)]],
            'buoys': [G(WX0 - 0.03, 0.83, z0 + 0.90) + [0.0], G(WX0 - 0.03, -0.83, z0 + 0.90) + [0.0]],
            'radar': G(RX, 0.0, zr_ + 0.99), 'setter': [0, r(zs(0.0) - WLE), r(XM), 0, 1],
            'garn': {'at': G(1.20, 0.50, z_deck(1.2)), 'ry': 0.0},
            'stamps': {'at': G(0.975, 0.34, z_deck(0.975)), 'ry': r(math.pi), 'n': 4},   # (steg 125d: to port aft, where the net tub stands; the table has their place)
            'cargo': [G(HC, 0.0, zl) + [0.0], G(1.10, 0.0, z_deck(1.1)) + [r(math.pi / 2)]]}

def bower(G): return {'kind': 'plog', 'kg': 14, 'fair': G(XF + 0.06, 0, zs(XF - 0.05) + 0.085), 'gypsy': G(WIND + 0.02, -0.129, rdeck(WIND, 0) + 0.215), 'side': 0, 'deck': False}

HX = 3.75                    # the hauler's station on the starboard cap, just aft of the wheelhouse
TUB = (2.375, -0.92)         # the bleeding tub along the starboard rail aft of the fisher at the hauler, clear of him (steg 125d: he stood in it at 3.10, -1.20)
# the jigging places on the rails, in the order the machines are bolted on (anchors.jigZ, F21): starboard between the hauler and the
# tub, port abreast of the hatch, then one more on each side aft, a good metre apart so the lines keep clear
JIG = [(1, 3.25), (-1, 2.75), (1, 0.55), (-1, 1.65)]   # (steg 125d: the starboard rail aft is the tub's and the table's now: forward of the tub and aft of the table)
HP, FOV = -0.30, 60          # the bridge view's pitch (rad) and field: the dash inside it (check())
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; r = lambda a: round(a, 3)
    z0, zs_, zh_, zr_ = wh_z(); hy = -(gunwale_y(HX) - 0.02); px, _ = POLE; f = cap_at(px, -1); sl = lamp_z(); zd0 = z_deck(WX0)
    return {'bower': bower(G), 'eye': G(SKIP[0], SKIP[1], z0 + 1.65), 'skipperAt': G(SKIP[0], SKIP[1], z0), 'hp': HP, 'fov': FOV, 'runs': 1,
            # the hands: the fisher at the hauler on the starboard rail, the one who guts at the table, one aft of the hatch, one by the wheelhouse's door
            'crewSpots': [G(HX - 0.10, -1.02, z_deck(HX)) + [1.57], G(1.425, -0.70, z_deck(1.425)) + [1.57], G(1.90, 0.0, z_deck(1.9)) + [3.14], G(WX0 - 0.35, -0.20, z_deck(WX0 - 0.35)) + [0.0]],
            # typed lights (B8; rule 23 (d)(i), under 12 m: an all-round white and the side lights; the game also lights the stern light)
            'lights': [[G(MX, 0, white_z()), [1, 0.95, 0.85], 'allround'], [G(LAMP_X + 0.012, WY + 0.068, sl), [1, 0.12, 0.1], 'port'], [G(LAMP_X + 0.012, -(WY + 0.068), sl), [0.1, 1, 0.35], 'stbd'],
                       [G(f.x - 0.105, f.y, zs(px) + 1.212), [1, 0.95, 0.85], 'stern'],
                       [G(WX1 + LEAN + 0.09, 0.0, zr_ - 0.115), [1, 0.95, 0.85], 'work'], [G(WX0 - 0.085, 0.0, zr_ - 0.11), [1, 0.95, 0.85], 'work']],
            'doors': [{'at': G(WX0 - 0.03, 0.0, zd0), 'w': r(2 * DOOR_W), 'h': DOOR_H, 'in': G(WX0 + 0.8, 0.0, z0), 'to': 'helm', 'hinge': 'slide'},
                      {'at': G(WX1 - 0.09, 0.30, z0), 'w': 0.64, 'h': 1.10, 'in': G(WX1 + 0.8, 0.30, z_deck(WX1) - 0.5), 'to': 'cabin', 'hinge': 'port'}],
            # the step down through the sliding door: a stair from the deck aft of the door to the sunk sole inside (the map's own link
            # does not take the 0.3 m step within the door's width; walktest: the sole was a part of its own, OB7)
            'stairs': [{'from': G(WX0 - 0.30, 0.0, z_deck(WX0 - 0.30)), 'to': G(WX0 + 0.55, 0.0, z0)}],
            'names': name_strips(G), 'nameHouse': name_house(G), 'marks': letters(G, H, MARKS, 0.0200, 48), 'calls': letters(G, H, CALLS, 0.008),
            'scr': {'plot': [G(*p) for p in plot_face(0.0186)], 'vhf': [G(*p) for p in vhf_face(0.0774)]},
            'ladder': {'low': r(-0.36), 'top': r(zs(0.05) + 0.30 - WLE)},
            # the work at sea, in its order (plastsjark-grunnlag kap. 6.2): the fisher at the starboard rail by the hauler; the bleeding tub
            # on the deck just aft of him; the gutting table is the boat's own, over the starboard bulwark (own; top: where the fish lie), the one
            # who guts on the deck inboard of it; the gutted fish go down the hold's hatch between them, on ice
            # (steg 125d, Jonas 15.11.2026, docs/planer/dekk/forslag.json: along the starboard rail in the work's order, the hauler, the tub,
            # the table and the hatch a throw from the one who guts; the hauler bleeds the fish himself and throws it in the tub (solo), and
            # nobody ices on deck: the fish go down the open hatch and are iced in the hold (nopack). gut: where the one who guts stands)
            'work': {'table': G(GX, -1.30, z_deck(GX)), 'tub': G(TUB[0], TUB[1], z_deck(TUB[0])), 'own': True, 'top': r(gut_top() - WLE), 'gut': G(1.425, -0.70, z_deck(1.425)) + [1.571], 'solo': True, 'nopack': True},
            'jigZ': [[sd, r(XM - x)] for sd, x in JIG],
            # (steg 125d: the hatch's opening [across, along], open while she fishes: the game draws the dark well and the lid tipped up on it)
            'hatchSize': [r(v) for v in (HOLD[3] - HOLD[2], HOLD[1] - HOLD[0])],
            'hatch': G(HC, 0.0, z_deck(HC) + 0.225), 'bunk': G(7.5, 0.5, z_deck(7.5) - 0.1), 'exhaust': G(STACK[0], STACK[1], zr_ + 1.56),
            'deck': {'y': r(z_deck(HC) - WLE), 'z': r(-(HC - XM))}, 'gw': r(zs(HC) - WLE),
            'stern': r(XM - XA), 'bow': r(-(XF - XM)), 'side': HB, 'beam': BEAM, 'pl': 3.3, 'rl': 1.4, 'open': False, 'hand': False,
            'pole': G(f.x - 0.08, f.y, zs(px) + 1.16), 'hauler': G(HX, hy, zs(HX) + 0.42), 'filler': G(FIL, ybw(FIL) - 0.12, z_deck(FIL) + 0.06),
            'kit': dict(kit_places(G), **potplaces.kit('plast31'))}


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
    Q = 2; out = []; D_ = lambda t, ok: out.append((t, ok)); ve, _ = displacement(WLE); v, amax = displacement(WL)
    D_('den tomme båten (spillets vannlinje, %.2f m over kjølen): %.2f t mot %.1f t i VESSELS (valg 18 A: disp er den tomme båten); lastet til %.2f m: %.2f t (%.1f t om bord), største snitt %.2f m2' % (WLE, ve, DISP, WL, v, v - ve, amax), abs(ve - DISP) / DISP < 0.05)
    xs = [XA + (XF - XA) * i / 400 for i in range(401)]; loa = XF - XA; D_('lengde over alt %.2f m (hekken til stevnens topp; baugrulla til %.2f) mot %.2f' % (loa, XF + 0.10, L), abs(loa - L) / L < 0.01)
    mb = max(hbs(x) for x in xs[::4]); D_('største bredde %.2f m (fenderlista %.2f) mot %.2f; vannlinja %.2f m, %.0f %%' % (2 * mb, 2 * mb + 0.07, BEAM, 2 * max(hbw(x) for x in xs), 100 * max(hbw(x) for x in xs) / mb), abs(2 * mb - BEAM) / BEAM < 0.03)
    dr = WL - min(kb(x) for x in xs if x >= X_KA); D_('dypgang %.2f m med kjølen lastet, %.2f tom (skoen 0,008 under) mot %.2f' % (dr, dr - WL + WLE, DRAFT), abs(dr - DRAFT) < 0.02)
    D_('fribord midtskips %.2f m, ved stevnen %.2f, ved hekken %.2f; dekket %.2f over vannet midtskips' % (zs(XM) - WL, zs(XF) - WL, zs(XA) - WL, z_deck(XM) - WL), z_deck(XM) - WL > 0.3)
    wz, lz = white_z(), lamp_z(); D_('den hvite rundtlysende %.2f m over sidelanternene (vedlegg I 2(d): minst 1 m)' % (wz - lz), wz - lz >= 1.0)
    hs, hw = lz - zs(LAMP_X), wz - zs(MX); D_('sidelanternene %.2f m over skroget, den hvite %.2f (vedlegg I 2(g): sidene høyst tre firedeler så høyt, %.2f)' % (hs, hw, 0.75 * hw), hs <= 0.75 * hw)
    px, _ = POLE; gy = gunwale_y(px); D_('masta med den hvite står %.1f m fra flaggstanga og over den: spillet gir vimpel (båten har mast)' % math.hypot(MX - px, gy), math.hypot(MX - px, gy) > 1.0 and wz > zs(px) + 1.2)
    tip = PROP[2] + PR; low = PROP[2] - PR
    D_('propellen Ø %.2f: %.2f m klaring til skroget over, %.2f til skoen under, %.2f til kjølen forut, %.2f til roret akter' % (2 * PR, zr(PROP[0]) - tip, low - 0.045, X_KA - PROP[0] - 0.07, PROP[0] - 0.07 - RX_), zr(PROP[0]) - tip > 0.08 and low - 0.045 > 0.05 and X_KA - PROP[0] - 0.07 > 0.1 and PROP[0] - 0.07 - RX_ > 0.1)
    z0, zs_, zh_, zr_ = wh_z(); ey = z0 + 1.65; D_('styrehuset: %.2f m under taket over dørken der skipperen står (brotest: 1.8 for den som står)' % (zr_ - z0), zr_ - z0 >= 1.8)
    D_('frontrutenes karm %.2f m over fordekket foran dem' % (zs_ - rdeck(WX1 + 0.05, 0)), zs_ - rdeck(WX1 + 0.05, 0) > 0.05); D_('øyet %.2f m over vinduskarmen, %.2f under vinduets overkant' % (ey - zs_, zh_ - ey), ey - zs_ > 0.4 and zh_ - ey > 0.05)
    c = sum(plot_face(0.02), V((0, 0, 0))) / 4; ang = math.degrees(math.atan2(ey - c.z, math.hypot(c.x - SKIP[0], c.y - SKIP[1]))); D_('kartplotteren %.0f grader under øyet (hp %.2f rad og fov %d: synsfeltet går ned til %.0f grader)' % (ang, HP, FOV, math.degrees(-HP) + FOV / 2), ang <= math.degrees(-HP) + FOV / 2)
    dw = wheel_c().x - SKIP[0]; D_('rattet %.2f m forut for øyet (skipperen står bak det, ikke i det)' % dw, 0.3 <= dw <= 0.55)
    D_('sløyebordet %.2f m over dekket' % (gut_top() - z_deck(GX)), 0.8 <= gut_top() - z_deck(GX) <= 0.95)
    # (the game's deck map, vessel3d.js deckMap: a floor needs 1.85 m free over it; a surface within 0.6 m and 1.6 m of a part one can step onto is joined to the
    # deck: the roof must not overhang the deck lower than that, nor lie near the hold's lid)
    head = zr_ - 0.03 - z_deck(WX0); lid = (WX0 - BRIM_O) - (HOLD[1] + 0.03); dh = (zr_ + BRIM_H) - (z_deck(HC) + 0.225)
    D_('taket henger %.2f m akter for akterveggen med %.2f m fri høyde over dekket (dekkskartet: 1.85, ellers høyst en celle, 0.2); %.2f m og %.2f m opp fra taket til lukelokket (knyttes til dekket under 0.6 m og 1.6 m)' % (BRIM_O, head, lid, dh), (head >= 1.85 or BRIM_O <= 0.2) and (lid > 0.6 or dh > 1.6))
    lk = z0 + 0.0; h = V((BOOM[0], 0, zr_ + BOOM[1])); D_('lossebommens krok henger %.2f m over dekket, bommens hode %.2f m aktenfor masta, over luka (%.2f til %.2f)' % (h.z - 0.095 - 0.55 - 0.17 - z_deck(BOOM[0]), MX - BOOM[0], HOLD[0], HOLD[1]), h.z - 0.82 - z_deck(BOOM[0]) > 2.1 and HOLD[0] < BOOM[0] < HOLD[1])
    lo = 0.36; D_('leiderens nederste trinn %.2f m under vannlinja (FOR-2013-11-22-1404 § 63: minst 0,30)' % lo, lo >= 0.30)
    sig = min(zs(x) - FEND[0] - z_kn(x) for x in MARKS[:2]); m4 = lambda R: (R[1] - R[0]) / (R[3] - R[2]); lad = -(LAD + 0.19 + 0.0165) - STERN[0]
    D_('merket %.0f cm høye bokstaver (§ 23: 15), kallesignalet %.1f; stripene %.2f og %.2f ganger så lange som de er høye; leideren %.2f m utenfor navnet på hekken' % (74 * (MARKS[3] - MARKS[2]), 74 * (CALLS[3] - CALLS[2]), m4(MARKS), m4(CALLS), lad), 74 * (MARKS[3] - MARKS[2]) > 15 and abs(m4(MARKS) - 4) < 0.1 and abs(m4(CALLS) - 4) < 0.1 and CALLS[1] < MARKS[0] - 0.3 and lad > 0.02)
    for t, ok_ in out: print(('OK   ' if ok_ else 'FEIL ') + t)
    return all(o for _, o in out)


SHOTS = [('bow3q', (17.5, -9.5, 3.6), (4.7, 0, 2.2), 38), ('stern3q', (-7.5, 8.0, 4.2), (4.0, 0, 2.2), 35), ('side', (4.7, 19, 2.4), (4.7, 0, 2.3), 35),
         ('above', (11.0, -7.0, 9.5), (4.5, 0, 2.0), 35), ('deck', (8.5, -4.0, 5.0), (4.8, 0, 2.0), 38)]
EYE = (SKIP[0], SKIP[1], z_wh() + 1.65)
ZC = 1.87                    # the working deck's height (for shots.py K5)
CLOSE = [('c_helm', (4.9, -0.2, 3.5), (6.1, -0.45, 2.8), 26, False, False), ('c_wh', (0.4, -3.2, 3.9), (5.2, 0.0, 2.8), 30, True, False),
         ('c_stern', (-2.6, -2.0, 2.4), (0.2, 0, 1.8), 32, True, False), ('c_bow', (11.0, -1.8, 3.4), (9.0, 0, 2.8), 30, False, False),
         ('c_aperture', (0.9, -3.0, 0.5), (0.8, 0, 0.55), 30, False, False), ('c_work', (2.6, -0.2, 5.2), (2.6, 0.1, 1.9), 32, False, False)]

def main():
    os.makedirs(OUT, exist_ok=True)
    if 'check' in sys.argv: sys.exit(0 if check() else 1)
    check(); reset(); colours(); solids, glass = build(True); join(solids, 'BOAT0'); join(glass, 'GLASS0')
    if 'fast' not in sys.argv and 'dry' not in sys.argv: beauty(OUT, 'pl31', WL, SHOTS)
    ex = {'frame': 'kystfiske: x starboard, y up from the waterline, z aft; metres', 'type': 'plastsjark', 'name': 'Plastsjark 31 fot', 'len': L, 'beam': BEAM, 'draft': DRAFT, 'anchors': anchors()}
    from havkit import calm_shade
    export_boat(build, to_game, to_game_n, OUT, 'plast31.glb', os.path.join(ROOT, 'src', 'data', 'boat-plast31.b64'), ex,
                side=(os.path.join(ROOT, 'src', 'data', 'boat-plast31-side.b64'), 4.7, 1.9, 11.5), dry='dry' in sys.argv, mid=middle, samples=128, shade_fix=lambda o: (calm_shade(o, big=0.20, side=0.05, off=0.06), even_shade(o)))


if __name__ == '__main__':
    main()
