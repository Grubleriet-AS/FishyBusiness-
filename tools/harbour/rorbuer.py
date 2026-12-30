"""The four rorbuer (steg 328, 29.12.2026, docs/planer/bygg-2.md B7; Jonas: «Alt som skal bygges må være av en høy grad av realisme og
gjennkjennbarhet»). Made after photographs of the fishermen's cabins of Lofoten and the coast north and south of it:

    enkel    the single cabin on its posts, its gable to the sea, a gallery in front and down one side, stockfish drying under the eaves
    dobbel   two cabins under one long roof, a door and a window or two to each, a gallery along the whole front with stairs to both
    gammel   the old one: low, boards that never saw paint or lost it, a turf roof with its log along the eaves, on stone and stumps
    sjohus   the sea house made into lodgings: two floors and a loft, the hoist beam still in the gable, a balcony over the quay

Each stands behind the same small pile quay, 14 m long, for boats of up to 15 m (core/07-harbours.js SITE_MAXLEN), and each comes in four colours
(anchors.farger; view3d/07-harbour-unit.js siteModel). The game sets it on the map's own ground (its posts go down into it) and lifts it clear of
the ground by anchors.foot (03-berths-naust.js siteLift).

    python3.11 tools/harbour/rorbuer.py <enkel|dobbel|gammel|sjohus>             -> src/data/harbour-rorbu(-d|-g|-h).b64, renders in out/
    python3.11 tools/harbour/rorbuer.py <look> se [shot ...] [farge=n]           -> only the renders to look at (SAMPLES=8 for quick ones)

Frame here: x along the quay face (y = 0, the middle x = 0), y inland, z up from mean sea level; the game's is x, z, -y."""
import sys
import butikker as BU                                              # (the bench, the buoys, the coils of rope)
from butikker import *
from kaiting import torrfisk

LOOKS = {'enkel': ('harbour-rorbu', 'Rorbu på påler med kai'), 'dobbel': ('harbour-rorbu-d', 'Dobbel rorbu med svalgang og kai'), 'gammel': ('harbour-rorbu-g', 'Gammel rorbu med torvtak og kai'), 'sjohus': ('harbour-rorbu-h', 'Sjøhus med rorbuer, balkong og kai')}
LOOK = next((a for a in sys.argv[1:] if a in LOOKS), 'enkel'); FILE, NAVN = LOOKS[LOOK]; M.LOOK = LOOK; SE = 'se' in sys.argv; FARGE = next((int(a[6:]) for a in sys.argv if a.startswith('farge=')), 0)
QX, QY = 7.0, 3.5                                                  # the quay: half its face, its depth (core/07d-rorbu.js RORBU.hl)
BENTS = [-6.75 + 2.25 * k for k in range(7)]; PILE_Y = (0.3, 1.75, 3.2); BOLL = [(-5.6, 0.5), (5.6, 0.5)]; LADDER = 3.35
# the shore the game's rorbuer stand on, about (their site is chosen where the shore is straight): how far down the posts reach
BANK = [(-3.0, -2.9), (0.0, -2.6), (1.5, -1.6), (3.4, -0.45), (5.2, 0.55), (7.4, 1.3), (9.6, 1.8), (12.0, 2.15), (14.0, 2.5), (16.5, 3.0), (21.0, 3.8)]
def bankz(y): return next((va + (vb - va) * (y - a) / (b - a) for (a, va), (b, vb) in zip(BANK, BANK[1:]) if a <= y <= b), BANK[0][1] if y < 0 else BANK[-1][1])
def foot(y): return bankz(y) - 2.8                                  # (deep enough where the whole house is lifted over the slope behind it)
def skraa(x0, x1, y0, y1, u): return [[x0, x1, y0, y0 + 2.2, u], [x0, x1, y0 + 2.2, y1, u, u + 1.5]]   # a house on a slope stands into it at the back, to under the sills of its windows
TIDE = lambda z: C['dyp'] if z < -0.9 else C['tang_'] if z < 0.45 else C['pelr'] if z < 1.2 else C['pel']
CUT = (-0.9, 0.45, 1.2)
def pel(A, p, q, r, rr, seg=8):
    """a pile standing in the sea: the weed and the barnacles end a little higher on one than on the next"""
    d = rr.uniform(-0.22, 0.18); acyl(A, p, q, r, lambda z: TIDE(z - d), seg, cuts=tuple(c + d for c in CUT))

# the walls are made white and painted down by the game: [red, ochre, white, ...] over what they were built in
HVITT = (0.86, 0.855, 0.81); GRAATT = (0.50, 0.47, 0.42)
FARGER = {'enkel': [(0.50, 0.115, 0.08), (0.74, 0.52, 0.19), None, (0.36, 0.085, 0.07)], 'dobbel': [(0.50, 0.115, 0.08), (0.36, 0.085, 0.07), (0.74, 0.52, 0.19), (0.24, 0.31, 0.27)],
          'gammel': [None, (0.45, 0.15, 0.105), (0.30, 0.22, 0.155), (0.60, 0.565, 0.50)], 'sjohus': [(0.74, 0.52, 0.19), None, (0.50, 0.115, 0.08), (0.36, 0.42, 0.44)]}[LOOK]
BUILT = GRAATT if LOOK == 'gammel' else HVITT
M.SONER[LOOK] = {4: ('kledd', 'e_kledd')}; HVIT = BU.HVIT

def farger2():
    farger(); c = (FARGER[FARGE] or BUILT) if SE else BUILT; C['_kledd'] = M.toner('kledd', c, 5, 0.09 if LOOK == 'gammel' else 0.07, 0.10, 'tre' if LOOK == 'gammel' else 'malt', 0.0 if LOOK == 'gammel' else 0.13)
    m('torv0', (0.29, 0.33, 0.14), 0.05, 'begrodd', 0.35, zone=3); m('torv1', (0.37, 0.40, 0.17), 0.05, zone=3); m('torv2', (0.24, 0.31, 0.12), 0.05, zone=3); m('torv3', (0.42, 0.38, 0.20), 0.05, zone=3); m('strae', (0.55, 0.51, 0.28), 0.05, zone=3); m('jord', (0.19, 0.14, 0.09), 0.05, 'grus', 0.0); m('never', (0.76, 0.70, 0.60), 0.15)
    m('fisk', (0.62, 0.54, 0.39), 0.2); m('blomst', (0.90, 0.90, 0.84), 0.1); m('stovel', (0.12, 0.22, 0.14), 0.4); m('glassk', (0.24, 0.42, 0.34), 0.9); m('tegl', (0.41, 0.20, 0.15), 0.1, 'betong', 0.10); m('svalg', (0.50, 0.455, 0.39), 0.08, 'tre', 0.0); m('kvitm', (0.80, 0.80, 0.77), 0.1, 'betong', 0.2)


# ---------- the quay ----------
def kaia(fine, rr):
    A = Acc('kaia'); bj = C['bjelke']
    if not fine:
        abox(A, -QX, QX, 0.0, QY, Q - 0.45, Q, C['trev']); abox(A, -QX, QX, 0.0, 0.3, Q, Q + 0.18, bj); [abox(A, x - 0.15, x + 0.15, y - 0.15, y + 0.15, foot(y), Q - 0.45, C['pelr']) for x in BENTS[::2] for y in (PILE_Y[0], PILE_Y[2])]; [abox(A, x - 0.15, x + 0.15, y - 0.15, y + 0.15, Q, Q + 0.7, bj) for x, y in BOLL]; ut(A); return
    planker(A, -QX, QX, 0.24, QY, Q, M.toner('plank', (0.47, 0.435, 0.385), 5, 0.15, 0.08, 'tre', 0.0), rr, 0.19, md=C['mork']); A.poly([(-QX, 0, Q - 0.055), (QX, 0, Q - 0.055), (QX, QY, Q - 0.055), (-QX, QY, Q - 0.055)], C['mork'], (0, 0, -1)); [A.poly([(g * QX, 0.24, Q), (g * QX, QY, Q), (g * QX, QY, Q - 0.055), (g * QX, 0.24, Q - 0.055)], C['trev'], (g, 0, 0)) for g in (-1, 1)]
    for a, b in ((-QX - 0.04, -1.2), (-1.18, LADDER - 0.42), (LADDER + 0.42, QX + 0.04)): beam(A, (a, 0.13, Q + 0.05), (b, 0.13, Q + 0.05 + rr.uniform(-0.01, 0.01)), 0.27, 0.25, bj)
    for y in (0.3, 1.3, 2.3, 3.25): abox(A, -QX, QX, y - 0.08, y + 0.08, Q - 0.27, Q - 0.055, bj, ('+z',))
    for i, x in enumerate(BENTS):
        abox(A, x - 0.12, x + 0.12, -0.05, QY - 0.05, Q - 0.52, Q - 0.27, bj); [pel(A, (x + rr.uniform(-0.05, 0.05), y + rr.uniform(-0.04, 0.04), foot(y)), (x, y, Q - 0.52), rr.uniform(0.135, 0.165), rr, 8) for y in PILE_Y]
        if i % 2: [beam(A, (x + 0.17 + 0.05 * k, PILE_Y[0 if k else 2], -0.6), (x + 0.17 + 0.05 * k, PILE_Y[2 if k else 0], Q - 0.6), 0.05, 0.17, bj) for k in (0, 1)]
        if abs(x - LADDER) > 0.6: pel(A, (x + rr.uniform(-0.03, 0.03), -0.16, foot(0)), (x, -0.16, Q + rr.uniform(0.18, 0.32)), 0.135, rr, 8)
        if i % 2 == 0: tang(A, (x, 0.3), 0.15, rr, C['tang_'], C['dyp'], -0.5, 0.45, 6)
    beam(A, (-QX, -0.02, 0.75), (QX, -0.02, 0.75), 0.10, 0.2, C['pelr'])
    for x, y in BOLL: acyl(A, (x, y, Q - 0.3), (x, y, Q + 0.68), 0.155, lambda z: bj if z > Q + 0.42 else C['pel'], 11, cuts=(Q + 0.42,)); acyl(A, (x, y, Q + 0.68), (x, y, Q + 0.72), 0.13, lambda z: C['trev'], 11); acyl(A, (x, y, Q + 0.30), (x, y, Q + 0.38), 0.163, lambda z: C['tau_'], 11)
    stige(A, LADDER, Q, -3.0, C['galvd']); [(dekklett(A, (x, -0.38, Q - 1.0), C['dekk_'], 0.36, 0.11), tau(A, [(x - 0.07, -0.3, Q - 0.70), (x, -0.02, Q + 0.18), (x, 0.24, Q + 0.18)], 0.016, C['tau_'], 4)) for x in (-3.4, 1.15, 5.6)]
    ut(A, lambda p, mt, n: M.dekkvaer(p, mt, n) if p.z > Q - 0.02 else None)

dekklett = M.D.dekklett


# ---------- under the house, the gallery, the stairs ----------
def under(A, x0, x1, y0, y1, z, nx, ny, rr, stein=False):
    """the posts under a house's sills (z their foot over the deck's height), braced where they are tall; stein: on dry stone"""
    X = [x0 + 0.2 + (x1 - x0 - 0.4) * k / (nx - 1) for k in range(nx)]; Y = [y0 + 0.2 + (y1 - y0 - 0.4) * k / (ny - 1) for k in range(ny)]; zt = Q + z
    for y in Y:
        abox(A, x0 + 0.03, x1 - 0.03, y - 0.10, y + 0.10, zt - 0.22, zt, C['bjelke'], ('+z',))
        for x in X:
            if stein and y > Y[0] + 0.1:
                zf = foot(y); n = max(2, round((zt - 0.22 - zf) / 0.34)); [obox(A, (x + rr.uniform(-0.05, 0.05), y + rr.uniform(-0.05, 0.05), zf + (zt - 0.22 - zf) * (k + 0.5) / n), (0.34 - 0.02 * k * rr.random(), 0.05 * rr.uniform(-1, 1), 0), (0, 0.30, 0), (0, 0, (zt - 0.22 - zf) / n / 2 - 0.006), C['steinv' if k < n / 2 else 'steinm']) for k in range(n)]
            else: pel(A, (x + rr.uniform(-0.05, 0.05), y + rr.uniform(-0.05, 0.05), foot(y)), (x, y, zt - 0.2), 0.135, rr, 8)
    A.poly([(x0, y0, zt), (x1, y0, zt), (x1, y1, zt), (x0, y1, zt)], C['mork'], (0, 0, -1))
    for a, b in zip(X, X[1:]): beam(A, (a, Y[0] - 0.16, zt - 1.7), (b, Y[0] - 0.16, zt - 0.25), 0.045, 0.15, C['bjelke']); beam(A, (a, Y[0] - 0.21, zt - 0.25), (b, Y[0] - 0.21, zt - 1.7), 0.045, 0.15, C['bjelke'])
    for x, g in ((X[0], -1), (X[-1], 1)): beam(A, (x + g * 0.16, Y[0], zt - 1.6), (x + g * 0.16, Y[1], zt - 0.25), 0.045, 0.15, C['bjelke'])

def sval(A, x0, x1, y0, y1, z, rr, bein=True, langs='x', kant='hvitk'):
    """a gallery's floor of planks, its rim and its posts"""
    planker(A, x0, x1, y0, y1, Q + z, [C['svalg'], C['trev'], C['paller']], rr, 0.14, 0.012, langs, 0.035); abox(A, x0 + 0.02, x1 - 0.02, y0 + 0.02, y1, Q + z - 0.22, Q + z - 0.036, C['bjelke']); [abox(A, *q, Q + z - 0.2, Q + z + 0.004, C[kant]) for q in ((x0 - 0.03, x1 + 0.03, y0 - 0.03, y0), (x0 - 0.03, x0, y0, y1), (x1, x1 + 0.03, y0, y1))]
    if bein: n = max(2, round((x1 - x0) / 2.6) + 1); [pel(A, (x + rr.uniform(-0.04, 0.04), y0 + 0.14, foot(y0)), (x, y0 + 0.14, Q + z - 0.2), 0.11, rr, 7) for x in [x0 + 0.15 + (x1 - x0 - 0.3) * k / (n - 1) for k in range(n)]]

def rekkverk(A, P, z, mt, slag='bord', h=0.98):
    """a railing along the points P (x, y): its posts, its top, and two boards, or balusters ('spiler'), or a cross in each bay ('kryss')"""
    z = Q + z
    for i, (p, q) in enumerate(zip(P, P[1:])):
        p, q = V((*p, 0)), V((*q, 0)); L_ = (q - p).length; n = max(1, math.ceil(L_ / 1.55)); d = (q - p) / L_; v = V((-d.y, d.x, 0))
        for k in range(1 if i else 0, n + 1): c = p + d * (L_ * k / n); obox(A, c + up(z + h / 2), d * 0.042, v * 0.042, up(h / 2), mt, ('-z',))
        beam(A, p - d * 0.05 + up(z + h + 0.02), q + d * 0.05 + up(z + h + 0.02), 0.13, 0.04, mt)
        if slag == 'bord': [beam(A, p + up(z + a) + v * 0.05, q + up(z + a) + v * 0.05, 0.022, 0.12, mt) for a in (0.30, 0.62)]
        else:
            beam(A, p + up(z + 0.12), q + up(z + 0.12), 0.045, 0.07, mt); beam(A, p + up(z + h - 0.08), q + up(z + h - 0.08), 0.045, 0.07, mt)
            if slag == 'kryss': [(beam(A, p + d * (L_ * k / n) + up(z + 0.14), p + d * (L_ * (k + 1) / n) + up(z + h - 0.1), 0.03, 0.07, mt), beam(A, p + d * (L_ * k / n) + up(z + h - 0.1) + v * 0.031, p + d * (L_ * (k + 1) / n) + up(z + 0.14) + v * 0.031, 0.03, 0.07, mt)) for k in range(n)]
            else: ns = round(L_ / 0.125); [obox(A, p + d * (L_ * (k + 0.5) / ns) + up(z + h / 2 + 0.02), d * 0.021, v * 0.013, up(h / 2 - 0.09), mt, ('+z', '-z')) for k in range(ns)]

def trinn(A, x, b, y, z, mt, rekk=True):
    """steps from the quay up to a floor z over it, going up inland to y; a rail on each side"""
    n = max(2, round(z / 0.19)); dy = 0.27; yb = y - n * dy
    for k in range(1, n): zz = Q + z * k / n; abox(A, x - b / 2, x + b / 2, y - (n - k + 1) * dy + dy * 0.0 - 0.02, y - (n - k) * dy, zz - 0.04, zz, C['svalg'])
    for g in (-1, 1): p, q = V((x + g * (b / 2 + 0.03), yb + dy * 0.3, Q + 0.02)), V((x + g * (b / 2 + 0.03), y, Q + z - 0.1)); beam(A, p, q, 0.05, 0.2, C['trev'])
    if rekk:
        for g in (-1, 1): X = x + g * (b / 2 + 0.03); abox(A, X - 0.04, X + 0.04, yb + 0.05, yb + 0.13, Q, Q + 0.92, mt, ('-z',)); beam(A, (X, yb + 0.06, Q + 0.94), (X, y + 0.05, Q + z + 0.98), 0.08, 0.05, mt); beam(A, (X, yb + 0.09, Q + 0.5), (X, y + 0.05, Q + z + 0.5), 0.03, 0.09, mt)

def fisk(A, p, q, rr, cc=0.17):
    """stockfish over a pole from p to q"""
    p, q = V(p), V(q); d = (q - p).normalized(); L_ = (q - p).length; acyl(A, p - d * 0.15, q + d * 0.15, 0.032, lambda z: C['trev'], 6); v = V((-d.y, d.x, 0)); n = round(L_ / cc)
    [torrfisk(A, p + d * (L_ * (k + 0.5) / n + rr.uniform(-0.02, 0.02)), C['fisk'], rr, rr.uniform(0.44, 0.60), v) for k in range(n)]

def stovler(A, x, y, z):
    for k in (0, 1): bx = x + 0.15 * k; acyl(A, (bx, y - 0.03 * k, z + 0.03), (bx, y - 0.03 * k, z + 0.37), 0.05, lambda q: C['stovel'], 8, r1=0.056); obox(A, (bx, y - 0.09 - 0.03 * k, z + 0.045), (0.045, 0, 0), (0, 0.11, 0), (0, 0, 0.045), C['stovel'])

def blomkasse(A, w, s, z, b, rr):
    """a box of flowers under a window"""
    w.box(A, s - b / 2, s + b / 2, Q + z - 0.27, Q + z - 0.08, 0.06, 0.24, C['hvitk']); [obox(A, w.P(s - b / 2 + 0.06 + (b - 0.12) * k / 9, Q + z - 0.02 + rr.uniform(-0.02, 0.05), 0.15 + rr.uniform(-0.05, 0.05)), (0.045, 0.02, 0), (-0.02, 0.045, 0), (0, 0, 0.045), C[('torv2', 'rodt', 'blomst', 'torv0')[k % 4]]) for k in range(10)]

def ror_pipe(A, x, y, z0, z1):
    """a stove pipe through the roof with its hat"""
    acyl(A, (x, y, z0), (x, y, z1), 0.09, lambda z: C['svart'], 9); acyl(A, (x, y, z1 + 0.10), (x, y, z1 + 0.18), 0.17, lambda z: C['svart'], 9, r1=0.03); [beam(A, (x + a, y, z1 - 0.02), (x + a, y, z1 + 0.12), 0.015, 0.015, C['svart']) for a in (-0.07, 0.07)]; acyl(A, (x, y, z0 + 0.05), (x, y, z0 + 0.4), 0.15, lambda z: C['galvd'], 9, r1=0.10)


# ---------- the single cabin ----------
W6 = (2, 3)
def bygg_enkel(rr):
    A = Acc('del'); kl = C['_kledd']; hk = C['hvitk']; bl = m('taksink', (0.36, 0.375, 0.38), 0.25, 'blikk', 0.16); d1 = m('dorfarge', (0.17, 0.25, 0.30), 0.3, 'malt', 0.06); x0, x1, y0, y1 = -3.3, 3.3, 5.2, 13.2; F = 0.8; z = F + 0.85
    under(A, x0, x1, y0, y1, F - 0.36, 3, 4, rr); Vm, zr = M.hus(x0, x1, y0, y1, F + 2.75, 2.65, 'y', 'staa', kl, ('bolge', bl), hk, {'f': [('v', 1.35, z, 0.88, 1.2, W6), ('v', 5.25, z, 0.88, 1.2, W6), ('d', 3.3, F, 0.92, 2.0, d1, (0.42, 0.55, 1.15)), ('v', 3.3, F + 3.05, 0.72, 0.92, (2, 2))], 'h': [('v', s, z, 0.88, 1.2, W6) for s in (1.6, 4.4)] + [('v', 6.8, z + 0.3, 0.7, 0.9, (2, 2))], 'v': [('v', s, z, 0.88, 1.2, W6) for s in (1.6, 6.4)] + [('v', 4.0, z + 0.3, 0.7, 0.9, (2, 2))], 'b': [('v', 1.6, z + 0.1, 0.7, 0.9, (2, 2)), ('v', 3.3, F + 3.05, 0.72, 0.92, (2, 2))]}, zb=F - 0.36, renne=C['galvd'], monne=m('moneblikk', (0.32, 0.33, 0.33), 0.25, 'jern', 0.12), seed=101, damp=0.84, rows=4, moss=0.1)
    f, h = Vm['f'], Vm['h']; sx0, sx1 = x0 - 0.15, x1 + 1.45; sval(A, sx0, sx1, QY, y0, F - 0.05, rr); sval(A, x1, sx1, y0, 8.6, F - 0.05, rr, False, 'y'); [pel(A, (sx1 - 0.14, y, foot(y)), (sx1 - 0.14, y, Q + F - 0.25), 0.11, rr, 7) for y in (6.3, 8.45)]
    tx = -0.0; yf = QY + 0.08; rekkverk(A, [(sx0 + 0.06, y0 - 0.05), (sx0 + 0.06, yf), (tx - 0.62, yf)], F - 0.05, hk); rekkverk(A, [(tx + 0.62, yf), (sx1 - 0.06, yf), (sx1 - 0.06, 8.52), (x1 + 0.08, 8.52)], F - 0.05, hk); trinn(A, tx, 1.05, QY, F - 0.05, hk)
    lampe(A, f, 4.2, Q + F + 2.05, C['svart'], C['lampe']); pipe(A, x0 + 2.3, 10.2, zr - 1.3, zr + 0.75, 0.55, C['tegl'], C['svart']); nedlop(A, h, 7.8, Q + F + 2.65, Q + F - 0.4, C['galvd'], 0.1, 0.42); f.box(A, 2.2, 4.4, Q + F + 2.35, Q + F + 2.62, 0.0, 0.05, hk, ('+y',)); tekst('RORBU', 0.2, d1, tuple(f.P(3.3, Q + F + 2.485, 0.06)))
    # the pole on its two high posts at the gallery's corner, with the stockfish; the bench, the table, the boots, buoys on the wall
    for y in (QY + 0.14, 8.45): acyl(A, (sx1 - 0.14, y, Q + F - 0.1), (sx1 - 0.14, y, Q + F + 2.65), 0.07, lambda q: C['trev'], 8, r1=0.055)
    fisk(A, (sx1 - 0.14, QY + 0.45, Q + F + 2.5), (sx1 - 0.14, 8.1, Q + F + 2.5), rr); benkA(A, x1 + 0.32, 6.6, F - 0.05); stovler(A, 0.72, y0 - 0.16, Q + F - 0.05); BU.blaaseklase(A, h.P(3.0, Q + F + 2.45, 0.1), 4, rr); blomkasse(A, f, 5.25, z, 0.9, rr); blomkasse(A, f, 1.35, z, 0.9, rr)
    ut(A); return dict(foot=skraa(x0, x1, y0, y1, Q + F - 0.58) + [[sx0, sx1, QY, y0, Q + F - 0.27], [x1, sx1, y0, 8.6, Q + F - 0.27]], hus=(x0, x1, y0, y1, zr), door=(0.0, y0 - 0.6, Q + F - 0.05), lamps=[(0.9, y0 - 0.12, Q + F + 2.05)], sval=(sx0, sx1, QY, 8.6, Q + F + 1.0))

def benkA(A, x, y, z, a=math.pi / 2, l=1.5):
    """a bench along the wall, its back to it (a: the way it runs)"""
    u = V((math.cos(a), math.sin(a), 0)); v = V((u.y, -u.x, 0)); c = V((x, y, Q + z)); [obox(A, c + v * o + up(0.44), u * (l / 2), v * 0.055, up(0.018), C['groennp']) for o in (-0.12, 0.0, 0.12)]; [obox(A, c - v * 0.2 + up(q), u * (l / 2), v * 0.012, up(0.055), C['groennp']) for q in (0.66, 0.82)]; [obox(A, c + u * (g * (l / 2 - 0.18)) + up(0.21), u * 0.03, v * 0.16, up(0.21), C['svart']) for g in (-1, 1)]; [obox(A, c + u * (g * (l / 2 - 0.18)) - v * 0.19 + up(0.62), u * 0.03, v * 0.02, up(0.26), C['svart']) for g in (-1, 1)]


# ---------- the double one ----------
def bygg_dobbel(rr):
    A = Acc('del'); kl = C['_kledd']; hk = C['hvitk']; sk = m('skifertak', (0.29, 0.30, 0.31), 0.25, 'skifer', 0.05); da = m('dorblaa', (0.14, 0.27, 0.40), 0.3, 'malt', 0.06); db = m('dorgronn', (0.13, 0.29, 0.22), 0.3, 'malt', 0.06); x0, x1, y0, y1 = -6.4, 6.4, 5.4, 12.4; F = 0.75; z = F + 0.85
    under(A, x0, x1, y0, y1, F - 0.36, 5, 3, rr); Vm, zr = M.hus(x0, x1, y0, y1, F + 2.7, 2.75, 'x', 'staa', kl, ('plan', sk), hk, {'f': [('v', s, z, 0.95, 1.2, W6) for s in (1.15, 4.75, 8.05, 11.65)] + [('d', 2.95, F, 0.92, 2.0, da, (0.42, 0.55, 1.15)), ('d', 9.85, F, 0.92, 2.0, db, (0.42, 0.55, 1.15))], 'h': [('v', s, z, 0.9, 1.2, W6) for s in (1.9, 5.1)] + [('v', 3.5, F + 3.0, 0.75, 0.95, (2, 2))], 'v': [('v', s, z, 0.9, 1.2, W6) for s in (1.9, 5.1)] + [('v', 3.5, F + 3.0, 0.75, 0.95, (2, 2))], 'b': [('v', s, z + 0.25, 0.75, 0.9, (2, 2)) for s in (1.8, 4.6, 8.2, 11.0)]}, zb=F - 0.36, renne=C['galvd'], monne=m('moneblikk', (0.30, 0.31, 0.32), 0.25, 'jern', 0.10), seed=102, damp=0.86, rows=4, moss=0.12)
    f = Vm['f']; f.box(A, 6.34, 6.46, Q + F - 0.36, Q + F + 2.7, 0.0, 0.05, hk, ('+y',)); xs = (x0 + 2.95, x0 + 9.85); yf = QY + 0.08; sval(A, x0, x1, QY, y0, F - 0.05, rr)
    rekkverk(A, [(x0 + 0.06, y0 - 0.05), (x0 + 0.06, yf), (xs[0] - 0.62, yf)], F - 0.05, hk, 'kryss'); rekkverk(A, [(xs[0] + 0.62, yf), (xs[1] - 0.62, yf)], F - 0.05, hk, 'kryss'); rekkverk(A, [(xs[1] + 0.62, yf), (x1 - 0.06, yf), (x1 - 0.06, y0 - 0.05)], F - 0.05, hk, 'kryss')
    for x, n_, dm in ((xs[0], '1', da), (xs[1], '2', db)):
        trinn(A, x, 1.05, QY, F - 0.05, hk); s = x - x0; lampe(A, f, s + 0.75, Q + F + 1.95, C['svart'], C['lampe']); f.box(A, s - 0.85, s - 0.62, Q + F + 1.7, Q + F + 1.95, 0.0, 0.04, hk, ('+y',)); tekst(n_, 0.2, dm, tuple(f.P(s - 0.735, Q + F + 1.825, 0.05)))
        takflate(A, (x - 0.95, y0 - 0.95, Q + F + 2.14), (x + 0.95, y0 - 0.95, Q + F + 2.14), (x - 0.95, y0, Q + F + 2.40), (x + 0.95, y0, Q + F + 2.40), 'plan', sk, rr, hk, rows=1); [beam(A, (x + g * 0.82, y0 - 0.03, Q + F + 1.55), (x + g * 0.82, y0 - 0.8, Q + F + 2.16), 0.06, 0.06, hk) for g in (-1, 1)]; beam(A, (x - 0.97, y0 - 0.94, Q + F + 2.15), (x + 0.97, y0 - 0.94, Q + F + 2.15), 0.03, 0.12, hk)
    for x in (x0 + 3.9, x1 - 3.9): pipe(A, x, (y0 + y1) / 2 + 0.45, zr - 0.9, zr + 0.75, 0.6, C['tegl'], C['svart'])
    [nedlop(A, f, s, Q + F + 2.6, Q + F - 0.4, C['galvd'], 0.1, 0.42) for s in (0.14, f.L - 0.14)]; benkA(A, -0.55, y0 - 0.32, F - 0.05, 0.0, 1.3); benkA(A, 5.35, y0 - 0.32, F - 0.05, 0.0, 1.2); stovler(A, xs[0] + 0.62, y0 - 0.16, Q + F - 0.05); BU.blaaseklase(A, f.P(6.4, Q + F + 2.5, 0.12), 5, rr); BU.hyre(A, f.P(8.95, Q + F + 1.75, 0.16), (1, 0.15, 0), C['hyrea'], C['hyrea'], False); [blomkasse(A, f, s, z, 0.95, rr) for s in (1.15, 11.65)]
    ut(A); return dict(foot=skraa(x0, x1, y0, y1, Q + F - 0.58) + [[x0, x1, QY, y0, Q + F - 0.27]], hus=(x0, x1, y0, y1, zr), door=(xs[0], y0 - 0.6, Q + F - 0.05), lamps=[(x + 0.75, y0 - 0.12, Q + F + 1.95) for x in xs], sval=(x0, x1, QY, y0, Q + F + 1.0))


# ---------- the old one, its roof of turf ----------
def torvfarge(p, mt, n):
    """turf is not one green: patches of moss, of yellow grass and of heather, drifting into each other"""
    if not mt.name.startswith('torv0'): return None
    a = 0.5 + 0.5 * math.sin(p.x * 1.1 + 1.7 * math.sin(p.y * 0.9 + p.z)); b = 0.5 + 0.5 * math.sin(p.x * 0.7 - p.y * 1.3 + 2.0 * math.sin(p.x * 0.45)); h = hash1(int(p.x * 7 + 300), int(p.y * 7 + 300), 5); f = 0.80 + 0.30 * h - 0.18 * b
    return (f * (0.90 + 0.55 * a * a), f * (0.95 + 0.18 * a), f * (0.95 - 0.10 * a + 0.15 * b))

def torvtak(x0, x1, y0, y1, ze, rise, rr, oh=0.45, og=0.35):
    """a turf roof along x: boards and birch bark, the turf on them, held by a log on its hooks along each eave, grass standing up from it"""
    A = Acc('torv'); B_ = Acc('torvved'); c = (y0 + y1) / 2; W_ = (y1 - y0) / 2; k = rise / W_; e = Q + ze; zr = e + rise; a0, a1 = x0 - og, x1 + og; nu, nv = 44, 12; T = lambda x, g, d, o=0.0: V((x, c + g * d, zr - k * d)) + V((0, g * k, 1)).normalized() * o; Dd = W_ + oh
    o = lambda i, j, g: 0.23 + 0.05 * math.sin(i * 0.8 + g) * math.sin(j * 0.75 + 2 * g) + 0.055 * hash1(i, j, 7 + g) - (0.05 if j == nv else 0)
    for g in (-1, 1):
        B_.poly([T(a0, g, 0), T(a1, g, 0), T(a1, g, Dd), T(a0, g, Dd)], C['trev'], (0, -g * k, -1)); beam(B_, T(a0, g, Dd - 0.02, 0.02), T(a1, g, Dd - 0.02, 0.02), 0.10, 0.035, C['never'])
        P = [[T(a0 + 0.06 + (a1 - a0 - 0.12) * i / nu, g, (Dd - 0.14) * j / nv, o(i, j, g)) for j in range(nv + 1)] for i in range(nu + 1)]
        for i in range(nu):
            for j in range(nv): A.poly([P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]], C['torv0'], (0, g * k, 1))
            A.poly([P[i][nv], P[i + 1][nv], T(a0 + 0.06 + (a1 - a0 - 0.12) * (i + 1) / nu, g, Dd - 0.12), T(a0 + 0.06 + (a1 - a0 - 0.12) * i / nu, g, Dd - 0.12)], C['jord'], (0, g, -0.2))
        for i, q in ((0, -1), (nu, 1)):
            for j in range(nv): d0, d1 = (Dd - 0.14) * j / nv, (Dd - 0.14) * (j + 1) / nv; X_ = a0 + 0.06 if i == 0 else a1 - 0.06; A.poly([P[i][j], P[i][j + 1], T(X_, g, d1), T(X_, g, d0)], C['jord'], (q, 0, 0))
        acyl(B_, T(a0 - 0.1, g, Dd - 0.02, 0.13), T(a1 + 0.1, g, Dd - 0.02, 0.13 + rr.uniform(-0.02, 0.02)), 0.085, lambda z: C['trev'], 8); [tau(B_, [T(x, g, Dd - 0.9, 0.05), T(x, g, Dd + 0.06, 0.02), T(x, g, Dd + 0.09, 0.2)], 0.028, C['bjelke'], 5) for x in [a0 + 0.5 + (a1 - a0 - 1.0) * q / 4 for q in range(5)]]
        for x, q in ((a0, -1), (a1, 1)): beam(B_, T(x + q * 0.02, g, -0.05, 0.10), T(x + q * 0.02, g, Dd + 0.05, 0.08), 0.03, 0.30, C['svalg'])
        for q in range(420):
            x, d = rr.uniform(a0 + 0.12, a1 - 0.12), rr.uniform(0.0, Dd - 0.2); p = T(x, g, d, 0.25); h_ = rr.uniform(0.10, 0.34); m_ = C[rr.choice(('torv1', 'torv0', 'strae', 'strae', 'torv2'))]
            for _ in range(2): a = rr.uniform(0, 6.28); b_ = V((math.cos(a), math.sin(a), 0)); l_ = V((rr.uniform(-0.09, 0.09), rr.uniform(-0.09, 0.09), h_)); A.poly([p - b_ * 0.022, p + b_ * 0.022, p + l_], m_, (b_.y, -b_.x, 0.2)); A.poly([p - b_ * 0.022, p + b_ * 0.022, p + l_], m_, (-b_.y, b_.x, 0.2))
        for q in range(16): x, d = rr.uniform(a0 + 0.3, a1 - 0.3), rr.uniform(0.3, Dd - 0.4); obox(A, T(x, g, d, 0.42), (0.03, 0, 0), (0, 0.03, 0), (0, 0, 0.02), C['blomst'] if q % 3 else C['sandgul'])
    ut(A, torvfarge); ut(B_, M.takvaer(e, zr, 9, 0.1)); return zr

def bygg_gammel(rr):
    A = Acc('del'); kl = C['_kledd']; hk = m('gammelkarm', (0.74, 0.73, 0.68), 0.12, 'malt', 0.45); pd = m('plankedor', (0.40, 0.35, 0.29), 0.08, 'tre', 0.0); rd = m('gammeldor', (0.24, 0.34, 0.30), 0.12, 'malt', 0.4); x0, x1, y0, y1 = -5.0, 4.2, 5.0, 10.6; F = 0.55; z = F + 0.78; w4 = (2, 2); he = C['trev']
    under(A, x0, x1, y0, y1, F - 0.33, 4, 3, rr, True); Vm, _ = M.hus(x0, x1, y0, y1, F + 2.2, 2.15, 'x', 'staa', kl, None, hk, {'f': [('v', 1.15, z, 0.72, 0.85, w4), ('d', 2.55, F, 0.86, 1.82, rd), ('v', 4.0, z, 0.72, 0.85, w4), ('v', 5.6, z, 0.72, 0.85, w4)], 'h': [('v', 1.7, z + 0.15, 0.6, 0.7, w4), ('v', 2.8, F + 2.35, 0.5, 0.6, w4)], 'v': [('v', 2.8, z, 0.72, 0.85, w4), ('v', 2.8, F + 2.35, 0.5, 0.6, w4)], 'b': [('v', 3.4, z + 0.2, 0.6, 0.7, w4), ('v', 7.4, z + 0.2, 0.6, 0.7, w4)]}, zb=F - 0.33, seed=103, cc=0.235, damp=0.66, lys=1.05, hjorne=he, omr=hk)
    zr = torvtak(x0, x1, y0, y1, F + 2.2, 2.15, rr); f, h = Vm['f'], Vm['h']
    # the store at the east end: a wide door of planks, open a hand's breadth
    a, b = 6.75, 8.35; f.pl(A, a, b, Q + F, Q + F + 1.85, 0.03, C['mork']); [f.box(A, a + (b - a) * k / 11 + 0.004, a + (b - a) * (k + 1) / 11 - 0.004, Q + F + 0.03, Q + F + 1.83, 0.032, 0.06 + 0.005 * (k % 2), pd, ('+y',)) for k in range(11) if k != 5]; [f.box(A, *q, Q + F + 0.35 + 1.05 * i, Q + F + 0.47 + 1.05 * i, 0.066, 0.095, pd, ('+y',)) for q in ((a + 0.05, a + 0.7), (b - 0.7, b - 0.05)) for i in (0, 1)]; [f.box(A, c - 0.05, c + 0.05, Q + F, Q + F + 1.95, 0.0, 0.07, he, ('+y',)) for c in (a - 0.05, b + 0.05)]; f.box(A, a - 0.1, b + 0.1, Q + F + 1.85, Q + F + 1.97, 0.0, 0.07, he, ('+y',))
    # the walk in front of it, no rail; two steps of old planks at each door
    sval(A, x0, x1 + 0.3, QY, y0, F - 0.06, rr, kant='trev'); [abox(A, 2.55 + x0 - 0.7, 2.55 + x0 + 0.7, QY - 0.62 + 0.3 * k, QY - 0.02, Q, Q + 0.17 * (k + 1), C['svalg']) for k in (0, 1)]; [abox(A, 2.35 - 0.6, 2.35 + 0.6, QY - 0.62 + 0.3 * k, QY - 0.02, Q, Q + 0.17 * (k + 1), C['trev']) for k in (0, 1)]
    pipe(A, x0 + 3.2, (y0 + y1) / 2 + 0.1, zr - 0.5, zr + 0.95, 0.66, C['kvitm'], C['svart']); lampe(A, f, 3.3, Q + F + 1.72, C['svart'], C['lampe'])
    # along the wall: stockfish under the eave, glass floats, a net to dry, the oars, a tub
    fisk(A, (x0 + 4.9, y0 - 0.32, Q + F + 1.98), (x0 + 6.5, y0 - 0.32, Q + F + 1.98), rr); [beam(A, (x, y0 + 0.02, Q + F + 2.06), (x, y0 - 0.42, Q + F + 2.0), 0.05, 0.07, he) for x in (x0 + 4.75, x0 + 6.65)]
    [blaase(A, f.P(0.45 + 0.02 * k, Q + F + 1.72 - 0.21 * k, 0.12), 0.095, C['glassk'], C['tau_'], (0, 0, 1), 9) for k in range(4)]; tau(A, [f.P(0.45, Q + F + 1.9, 0.05), f.P(0.5, Q + F + 1.0, 0.12)], 0.012, C['tau_'], 4)
    for k in range(3): p, q = V((x0 + 8.75 + 0.1 * k, y0 - 0.30, Q + F - 0.05)), V((x0 + 8.95 + 0.06 * k, y0 - 0.06, Q + F + 2.0)); tau(A, [p, q], 0.021, C['endeved'], 5); obox(A, p + (q - p) * 0.12, (q - p) * 0.12, (0.06, 0, 0), (0, 0.008, 0), C['endeved'])
    tonne(A, (x0 + 0.5, y0 - 0.42, Q + F - 0.05), C['tonne_'], C['tonnej'], 0.7, 0.26, 14); benkA(A, x0 + 4.0, y0 - 0.34, F - 0.05, 0.0, 1.1)
    # the drying rack at the quay's east end
    for x in (4.75, 6.75): [beam(A, (x, 2.55 + g * 0.55, Q), (x, 2.55 - g * 0.06, Q + 2.15), 0.07, 0.07, C['trev'], (1, 0, 0)) for g in (-1, 1)]
    for y, zz in ((2.55, 2.1), (2.25, 1.62), (2.85, 1.62)): fisk(A, (4.85, y, Q + zz), (6.65, y, Q + zz), rr, 0.18)
    [beam(A, (x, 2.2, Q + 1.58), (x, 2.9, Q + 1.58), 0.05, 0.05, C['trev']) for x in (4.75, 6.75)]
    ut(A); return dict(foot=skraa(x0, x1, y0, y1, Q + F - 0.55) + [[x0, x1 + 0.3, QY, y0, Q + F - 0.28]], hus=(x0, x1, y0, y1, zr + 0.3), door=(x0 + 2.55, y0 - 0.6, Q + F - 0.06), lamps=[(x0 + 3.3, y0 - 0.12, Q + F + 1.72)], sval=(4.6, 6.9, 1.9, 3.2, Q + 2.2))


# ---------- the sea house ----------
def bygg_sjohus(rr):
    A = Acc('del'); kl = C['_kledd']; hk = C['hvitk']; sk = m('skifertak', (0.29, 0.30, 0.31), 0.25, 'skifer', 0.05); gd = m('gronndor', (0.12, 0.27, 0.20), 0.3, 'malt', 0.07); x0, x1, y0, y1 = -4.3, 4.3, 5.0, 13.6; F = 0.6; z1 = F + 0.85; z2 = F + 3.55; X = (x0 + x1) / 2
    under(A, x0, x1, y0, y1, F - 0.36, 4, 4, rr); Vm, zr = M.hus(x0, x1, y0, y1, F + 5.15, 3.75, 'y', 'staa', kl, ('plan', sk), hk, {'f': [('v', 1.25, z1, 0.95, 1.3, W6), ('x', 4.3, F, 2.2, 2.25), ('v', 7.35, z1, 0.95, 1.3, W6), ('v', 1.5, z2, 0.95, 1.3, W6), ('d', 4.3, F + 2.72, 0.95, 2.02, gd, (0.6, 1.1, 0.75)), ('v', 7.1, z2, 0.95, 1.3, W6)], 'h': [('v', s, z, 0.95, 1.3, W6) for s in (1.6, 4.3, 7.0) for z in (z1, z2)], 'v': [('v', s, z, 0.95, 1.3, W6) for s in (1.6, 4.3, 7.0) for z in (z1, z2)], 'b': [('v', s, z, 0.95, 1.3, W6) for s in (2.0, 6.6) for z in (z1, z2)] + [('v', 4.3, F + 5.5, 0.75, 0.95, (2, 2))]}, zb=F - 0.36, renne=C['galvd'], monne=m('moneblikk', (0.30, 0.31, 0.32), 0.25, 'jern', 0.10), seed=104, damp=0.84, rows=5, moss=0.15)
    f = Vm['f']; h = Vm['h']; dp = 1.6; P = f.P; a, b = 3.2, 5.4; zt = Q + F + 2.25
    # the boat's gear went in here once: the big doors stand open, glass in the wall behind them now and a room with a table in it
    for q, g in ((a, 1), (b, -1)): A.poly([P(q, Q + F, 0), P(q, Q + F, -dp), P(q, zt, -dp), P(q, zt, 0)], C['butikkvegg'], f.u * g)
    A.poly([P(a, Q + F, -dp), P(b, Q + F, -dp), P(b, zt, -dp), P(a, zt, -dp)], C['butikkvegg'], f.n); A.poly([P(a, Q + F + 0.01, 0), P(b, Q + F + 0.01, 0), P(b, Q + F + 0.01, -dp), P(a, Q + F + 0.01, -dp)], C['butikkgolv'], (0, 0, 1)); A.poly([P(a, zt, 0), P(b, zt, 0), P(b, zt, -dp), P(a, zt, -dp)], C['butikktak'], (0, 0, -1)); f.box(A, 4.1, 4.5, zt - 0.35, zt - 0.2, -0.95, -0.65, C['lampe'])
    f.box(A, 3.75, 4.85, Q + F + 0.70, Q + F + 0.75, -1.15, -0.5, C['hylle']); [f.box(A, s - 0.03, s + 0.03, Q + F, Q + F + 0.70, -0.85, -0.79, C['hylle']) for s in (3.85, 4.75)]; f.box(A, 3.4, 5.2, Q + F + 1.25, Q + F + 1.9, -dp + 0.005, -dp + 0.03, C['vare2']); f.box(A, 3.45, 5.15, Q + F + 1.3, Q + F + 1.85, -dp + 0.03, -dp + 0.035, C['skriv'])
    for s in (a, a + 1.1 - 0.035, b - 0.07): f.box(A, s, s + 0.07, Q + F, zt, -0.12, -0.05, hk)
    f.box(A, a, b, zt - 0.07, zt, -0.12, -0.05, hk); f.box(A, a, b, Q + F, Q + F + 0.12, -0.12, -0.05, hk); [f.box(A, p, q, Q + F, zt + 0.12, 0.0, 0.06, hk, ('+y',)) for p, q in ((a - 0.11, a), (b, b + 0.11))]; f.box(A, a - 0.11, b + 0.11, zt, zt + 0.12, 0.0, 0.07, hk, ('+y',))
    for q, g in ((a, -1), (b, 1)):
        c0, c1 = sorted((q + g * 0.13, q + g * 1.18)); 
        if c0 < 1.78 < c1 or c0 < 6.82 < c1: c0, c1 = (max(c0, 1.86), c1) if g < 0 else (c0, min(c1, 6.74))
        n = 8; [f.box(A, c0 + (c1 - c0) * k / n + 0.004, c0 + (c1 - c0) * (k + 1) / n - 0.004, Q + F + 0.05, zt - 0.02, 0.03, 0.08 + 0.005 * (k % 2), gd, ('+y',)) for k in range(n)]; [f.box(A, c0, c1, Q + F + e, Q + F + e + 0.11, 0.085, 0.115, gd, ('+y',)) for e in (0.3, 1.75)]
    # the deck in front, the balcony on its posts over it, the hoist beam and the loft's shut doors in the gable
    sval(A, x0 - 0.1, x1 + 0.1, QY, y0, F - 0.05, rr); [abox(A, x0 + 0.4, x1 - 0.4, QY - 0.3 * (2 - k), QY - 0.02, Q, Q + 0.18 * (k + 1), C['svalg']) for k in (0, 1)]; bz = F + 2.67; sval(A, x0 + 0.55, x1 - 0.55, QY + 0.1, y0, bz, rr, False)
    for x in (x0 + 0.68, x1 - 0.68): beam(A, (x, QY + 0.24, Q + F - 0.05), (x, QY + 0.24, Q + bz - 0.2), 0.13, 0.13, hk, (0, 1, 0)); beam(A, (x, QY + 0.28, Q + bz - 0.75), (x, y0 - 0.65, Q + bz - 0.2), 0.08, 0.08, hk)
    rekkverk(A, [(x0 + 0.61, y0 - 0.05), (x0 + 0.61, QY + 0.18), (x1 - 0.61, QY + 0.18), (x1 - 0.61, y0 - 0.05)], bz, hk, 'spiler'); M.loftsdor(A, f, 4.3, F + 5.55, 1.3, 1.5, gd, hk); M.heisbom(A, X, y0, Q + F + 7.65, 1.35)
    pipe(A, X - 0.1, 10.4, zr - 0.4, zr + 0.9, 0.66, C['tegl'], C['svart']); [nedlop(A, h, s, Q + F + 5.05, Q + F - 0.4, C['galvd'], 0.1, 0.42) for s in (8.3,)]; [lampe(A, f, s, Q + F + 2.45, C['svart'], C['lampe']) for s in (2.55, 6.05)]
    benkA(A, x0 + 1.2, y0 - 0.32, F - 0.05, 0.0, 1.4); BU.blaaseklase(A, f.P(8.3, Q + F + 2.5, 0.12), 5, rr); tonne(A, (x1 - 0.55, y0 - 0.5, Q + F - 0.05), C['tonne_'], C['tonnej'], 0.8, 0.29, 14); BU.taukveil(A, (x1 - 1.25, y0 - 0.45, Q + F - 0.05), 0.27, 0.2, C['nytau4'], n=3); [blomkasse(A, f, s, z2, 0.95, rr) for s in (1.5, 7.1)]
    # two chairs and a small table up there
    for x in (x0 + 1.4, x1 - 1.4): obox(A, (x, y0 - 0.55, Q + bz + 0.42), (0.22, 0, 0), (0, 0.22, 0), (0, 0, 0.02), C['hylle']); obox(A, (x, y0 - 0.33, Q + bz + 0.68), (0.22, 0, 0), (0, 0.015, 0), (0, 0, 0.2), C['hylle']); [obox(A, (x + p * 0.19, y0 - 0.55 + q * 0.19, Q + bz + 0.2), (0.02, 0, 0), (0, 0.02, 0), (0, 0, 0.2), C['hylle']) for p in (-1, 1) for q in (-1, 1)]
    ut(A); return dict(foot=skraa(x0, x1, y0, y1, Q + F - 0.58) + [[x0 - 0.1, x1 + 0.1, QY, y0, Q + F - 0.27]], hus=(x0, x1, y0, y1, zr), door=(X, y0 - 0.6, Q + F - 0.05), lamps=[(x0 + 2.55, y0 - 0.12, Q + F + 2.45), (x0 + 6.05, y0 - 0.12, Q + F + 2.45)], sval=(x0, x1, QY, y0, Q + bz + 1.0))


# ---------- the quay's own things, a little different at each ----------
def paa_kaia(rr):
    A = Acc('ting'); s = list(LOOKS).index(LOOK); kveil(A, (-4.7, 1.2, Q), 0.3, C['taub' if s % 2 else 'tau_'], 4, 0.022, rr, 2)
    if s == 0: kasse(A, (5.0, 2.7, Q), 0.05, C['kasseb'], fill=None); kasse(A, (5.0, 2.7, Q + 0.185), -0.04, C['kasseb'], fill=None); kasse(A, (5.95, 2.75, Q), 0.1, C['kasseg'], fill=None); garnhaug(A, (-5.9, 2.5, Q), 0.8, 0.6, 0.45, rr, C['garn'], C['tau_'], C['flott'], 9, 3, 0.05, True)
    if s == 1: M.teiner(A, -0.95, 1.7, 3, 0.05, rr, C['garn']); M.fat(A, 6.4, 2.9, C['fat'])
    if s == 2: garnhaug(A, (-5.6, 2.4, Q), 1.0, 0.7, 0.55, rr, C['garn'], C['tau_'], C['flott'], 10, 3, 0.05, True); tonne(A, (-3.9, 2.9, Q), C['tonne_'], C['tonnej'], 0.7, 0.26, 14)
    if s == 3: BU.aaretonne(A, 6.2, 2.7, rr); M.kassestabel(A, -6.1, 2.7, 0.03, 4, [C['kasseb'], C['kasser']], rr)
    ut(A)

def enkelt():
    """the simple version: the quay, the house as a block with its roof, its windows and its gallery"""
    e = m('e_kledd', FARGER[FARGE] or BUILT if SE else BUILT, 0.12); A = Acc('enkelt'); hk = C['hvitk']; T = {'enkel': m('e_tak', (0.35, 0.365, 0.37), 0.2), 'dobbel': m('e_tak2', (0.28, 0.29, 0.30), 0.2), 'gammel': m('e_torv', (0.32, 0.37, 0.16), 0.05, zone=3), 'sjohus': m('e_tak3', (0.28, 0.29, 0.30), 0.2)}[LOOK]; kaia(False, random.Random(1))
    x0, x1, y0, y1, F, ze, ri, ak = {'enkel': (-3.3, 3.3, 5.2, 13.2, 0.8, 2.75, 2.65, 'y'), 'dobbel': (-6.4, 6.4, 5.4, 12.4, 0.75, 2.7, 2.75, 'x'), 'gammel': (-5.0, 4.2, 5.0, 10.6, 0.55, 2.2, 2.4, 'x'), 'sjohus': (-4.3, 4.3, 5.0, 13.6, 0.6, 5.15, 3.75, 'y')}[LOOK]; BU.klump(A, x0, x1, y0, y1, F + ze, ri, ak, e, T)
    [abox(A, x - 0.13, x + 0.13, y - 0.13, y + 0.13, foot(y), Q + 0.1, C['pel']) for x in (x0 + 0.2, x1 - 0.2) for y in (y0 + 0.2, y1 - 0.2)]; abox(A, x0, x1, QY, y0, Q + F - 0.25, Q + F - 0.05, C['svalg'])
    vin = lambda S_, z, b, h, mt=C['mork']: [(abox(A, x - b / 2 - 0.1, x + b / 2 + 0.1, y0 - 0.02, y0, Q + z - 0.08, Q + z + h + 0.1, hk, ('+y',)), abox(A, x - b / 2, x + b / 2, y0 - 0.04, y0 - 0.02, Q + z, Q + z + h, mt, ('+y',))) for x in S_]
    rk = lambda a, b, z: [abox(A, a, b, QY + 0.05, QY + 0.1, Q + z + q, Q + z + q + 0.1, hk) for q in (0.4, 0.9)]
    if LOOK == 'enkel': vin((-1.95, 1.95), F + 0.85, 0.88, 1.2); vin((0,), F, 0.92, 2.0); vin((0,), F + 3.05, 0.72, 0.92); rk(-3.4, -0.6, F); rk(0.6, 4.7, F); abox(A, 3.3, 4.75, QY, 8.6, Q + F - 0.25, Q + F - 0.05, C['svalg'])
    if LOOK == 'dobbel': vin((-5.25, -1.65, 1.65, 5.25), F + 0.85, 0.95, 1.2); vin((-3.45, 3.45), F, 0.92, 2.0); rk(-6.4, -4.1, F); rk(-2.8, 2.8, F); rk(4.1, 6.4, F)
    if LOOK == 'gammel': vin((-3.85, -1.0, 0.6), F + 0.78, 0.72, 0.85); vin((-2.45,), F, 0.86, 1.82); vin((2.55,), F, 1.6, 1.85, C['trev'])
    if LOOK == 'sjohus': vin((-3.05, 3.05), F + 0.85, 0.95, 1.3); vin((-2.8, 2.8), F + 3.55, 0.95, 1.3); vin((0,), F, 2.2, 2.25); vin((0,), F + 5.55, 1.3, 1.5, C['groennp']); abox(A, -3.75, 3.75, QY + 0.1, y0, Q + F + 2.45, Q + F + 2.67, C['svalg']); rk(-3.75, 3.75, F + 2.67)
    ut(A)

def build(fine=True):
    M.S = M.Sett(); rr = random.Random({'enkel': 61, 'dobbel': 62, 'gammel': 63, 'sjohus': 64}[LOOK])
    if not fine: enkelt(); M.soner(M.S.o); return M.S.o, [box('noglass', 0, 0.01, 0, 0.01, -50, -49.99, C['ruteglass'])]
    kaia(True, rr); M.INFO = {'enkel': bygg_enkel, 'dobbel': bygg_dobbel, 'gammel': bygg_gammel, 'sjohus': bygg_sjohus}[LOOK](rr); paa_kaia(rr); M.soner(M.S.o); return M.S.o, [M.S.Gl.done()]

def anchors():
    G = lambda x, y, z=Q: [round(v, 3) for v in K.to_game((x, y, z))]; I = M.INFO; x0, x1, y0, y1, zr = I['hus']; a, b, c, d, t = I['sval']
    return {'face': {'x0': -QX, 'x1': QX, 'deck': Q}, 'bollards': [G(x, y, Q + 0.7) for x, y in BOLL], 'ladder': G(LADDER, -0.14), 'door': G(*I['door']), 'lamps': [G(*p) for p in I['lamps']],
            # [cx, cz, sx, sz, y0, y1] for the camera to stay out of; where the map's houses go
            'solids': [[round(v, 3) for v in ((p + q) / 2, -(r + s) / 2, q - p, s - r, -1.0, z)] for p, q, r, s, z in ((x0 - 0.45, x1 + 0.45, y0 - 0.4, y1 + 0.4, zr + 0.9), (a, b, c, d, t))], 'clear': [[-15.0, 1.0, 15.0, -21.0]],
            # what must clear the map's ground: [x0, x1, y0, y1 inland, its underside, and where it slopes the underside at y1] (03-berths-naust.js siteLift); the colours, over what it is built in
            'foot': [[-QX, QX, 0.4, QY, Q - 0.5]] + [[round(v, 3) for v in q] for q in I['foot']], 'farger': [[None if q is None else [round(q[i] / BUILT[i], 3) for i in range(3)]] for q in FARGER]}

SHOTS = {'sjo15': ((-4.0, -15.0, 3.6), (0.2, 7.0, 4.6), 26), 'sjo': ((17.0, -17.0, 7.0), (0.0, 6.5, 4.0), 32), 'kaia': ((6.2, 0.7, Q + 1.7), (-2.0, 5.4, Q + 1.9), 22), 'dor': ((-3.6, 1.0, Q + 1.7), (0.6, 5.4, Q + 2.2), 24), 'ost': ((15.0, 6.0, 5.4), (0.0, 8.0, 4.4), 28), 'vest': ((-13.0, -6.0, 5.0), (0.0, 7.0, 4.2), 28), 'over': ((14.0, -13.0, 18.0), (0.0, 7.0, 2.0), 30), 'bak': ((-9.0, 25.0, 7.0), (0.0, 9.0, 4.5), 28)}

def scene():
    s_ = 200; bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((-s_, -s_, 0), (s_, -s_, 0), (s_, s_, 0), (-s_, s_, 0))]); o = [obj_from_bm('water', bm, [mat('water', (0.03, 0.09, 0.12), 0.9)])]
    ys = [-30, -6, 0, 3, 5.5, 8, 11, 15, 20, 30, 50, 90]; X = [-80, -30, -14, -9, -5, -1.5, 2, 6, 10, 15, 30, 80]; f = lambda x, y: (bankz(y) - 0.3 if y < 21 else 3.5 + (y - 21) * 0.45) + (0.25 * math.sin(x * 0.9 + y * 0.7) + 0.2 * math.sin(x * 0.35 - y * 1.3)) * (0 if y < -3 else 1) if y > -6 else -4.0
    o.append(grid('shore', [[(x, y, f(x, y)) for y in ys] for x in X], lambda i, j: mat('r_grass', (0.27, 0.33, 0.16), 0.05) if ys[j] >= 11 else mat('r_stone', (0.33, 0.325, 0.30), 0.1) if ys[j] >= 3 else mat('r_tang', (0.20, 0.20, 0.13), 0.2), out=lambda c: (0, 0, 1))); return o

def main():
    os.makedirs(OUT, exist_ok=True); reset(); farger2(); solids, glass = build(True); print('%s: %d trekanter' % (LOOK, sum(len(p.vertices) - 2 for o in solids for p in o.data.polygons)), flush=True)
    if 'tell' in sys.argv and not SE: return
    join(solids, 'BOAT0'); join(glass, 'GLASS0')
    if SE:
        scene(); sr = bpyutil.setup_render; bpyutil.setup_render = lambda w_, h_, samples=32, **kw: sr(w_, h_, int(os.environ.get('SAMPLES', '16')), **kw); n = [a for a in sys.argv[1:] if a in SHOTS] or list(SHOTS); beauty(OUT, 'ro_' + LOOK, 0.0, [(k, *SHOTS[k]) for k in n]); return
    ex = {'frame': 'kystfiske rorbu: x along the quay face, y up from mean sea level, z out to sea; metres', 'name': NAVN, 'anchors': anchors()}
    export_boat(build, K.to_game, K.to_game_n, OUT, FILE + '.glb', os.path.join(ROOT, 'src', 'data', FILE + '.b64'), ex, side=None, dry='dry' in sys.argv)
    if 'dry' not in sys.argv: fjern(ROOT)


if __name__ == '__main__':
    main()
