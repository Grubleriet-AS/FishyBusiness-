"""The equipment shops (steg 327, 29.12.2026, docs/planer/bygg-2.md B6; Jonas: «Alt som skal bygges må være av en høy grad av realisme og
gjennkjennbarhet»). Made after photographs of old trading places, ship's chandlers and tackle shops along the coast:

    t  the old trading place    a white house of two floors with shop windows under their awnings, a dormer with a hoist, a red warehouse with its
                                gable to the sea, a timber pile quay
    u  the sea house            a tall red sea house and a long low one beside it, the goods hanging under the porch, boats on trailers
    s  the shop of today        a dark hall with a glass front and big letters, the workshop beside it, boats for sale on their trailers, sheet piling
    n  Finnsnes                 the first shop a new player sees: navy boards and white trim, the boat hall beside it, on the town's own quay (the
                                file and the frame are the old harbour-shop's)

What tells a shop from a plant and a yard is what stands outside it: rope on reels, buoys in bunches, oilskins, outboards on their stand, pots,
new fish boxes, boats on trailers, and lit windows full of goods. No real names on anything.

The quay of t, u and s is the common one (UNIT in core/01-world.js); the shops take the coastal boats, the berth is 24 m, no diesel and no ice.

    python3.11 tools/harbour/butikker.py <t|u|s|n>             -> src/data/harbour-unit-<look>.b64 (n: harbour-shop.b64), renders in out/
    python3.11 tools/harbour/butikker.py <look> se [shot ...]  -> only the renders to look at (SAMPLES=8 for quick ones)

Frame here: x along the quay face (y = 0, the middle x = 0), y inland, z up from mean sea level; the game's is x, z, -y."""
import sys
import verft as VE                                                 # (the boats ashore, the trestles, the winter covers)
from verft import *

LOOK = next((a for a in sys.argv[1:] if a in ('t', 'u', 's', 'n')), 't'); BY = LOOK == 'n'
LOOKS = {'t': dict(name='Utstyrsbutikk i et gammelt handelssted', door=(3.4, 3.4), crane=(0.16, 0.30, 0.48), truck=(0.90, 0.62, 0.10), tank=(0.62, 0.64, 0.60), band=(0.60, 0.13, 0.10), trim=(0.88, 0.88, 0.84), dcol=(0.86, 0.86, 0.82)),
         'u': dict(name='Utstyrsbutikk i et rødt sjøhus', door=(3.4, 3.4), crane=(0.16, 0.30, 0.48), truck=(0.90, 0.62, 0.10), tank=(0.62, 0.64, 0.60), band=(0.60, 0.13, 0.10), trim=(0.88, 0.88, 0.84), dcol=(0.86, 0.86, 0.82)),
         's': dict(name='Utstyrsbutikk med båtsalg og verksted', door=(4.4, 4.2), crane=(0.10, 0.27, 0.50), truck=(0.86, 0.36, 0.07), tank=(0.86, 0.87, 0.86), band=(0.90, 0.36, 0.07), trim=(0.12, 0.14, 0.16), dcol=(0.80, 0.82, 0.84)),
         'n': dict(name='Båt & fiskeutstyr på kaia i Finnsnes', door=(5.0, 4.6), crane=(0.10, 0.27, 0.50), truck=(0.86, 0.36, 0.07), tank=(0.86, 0.87, 0.86), band=(0.09, 0.18, 0.34), trim=(0.90, 0.90, 0.86), dcol=(0.80, 0.82, 0.84))}
L = LOOKS[LOOK]; M.LOOK = LOOK; M.L = L; M.DW, M.DH = L['door']; FILE = 'harbour-shop' if BY else 'harbour-unit-' + LOOK
E, B, BOT = 27.4, 24.4, -9.0; up = lambda z: V((0, 0, z))
APRON = (-19.0, 19.0, 9.6, 27.5)                                   # n: the yard behind the town's quay


def farger():
    VE.farger(); m('butikkvegg', (0.80, 0.75, 0.63), 0.1, emit=0.10); m('butikkgolv', (0.47, 0.38, 0.28), 0.2); m('butikktak', (0.62, 0.60, 0.55), 0.05); m('hylle', (0.66, 0.56, 0.42), 0.1); m('skriv', (0.86, 0.85, 0.80), 0.1)
    for k, c in enumerate(((0.74, 0.14, 0.10), (0.92, 0.68, 0.12), (0.10, 0.30, 0.58), (0.88, 0.88, 0.85), (0.14, 0.42, 0.26), (0.93, 0.42, 0.08), (0.25, 0.27, 0.29), (0.55, 0.42, 0.28))): m('vare%d' % k, c, 0.35)
    for k, c in enumerate(((0.09, 0.27, 0.56), (0.10, 0.40, 0.30), (0.92, 0.42, 0.10), (0.84, 0.83, 0.77), (0.66, 0.56, 0.36), (0.70, 0.13, 0.12))): m('nytau%d' % k, c, 0.2)
    for k, c in enumerate(((0.93, 0.38, 0.08), (0.94, 0.52, 0.10), (0.86, 0.30, 0.38), (0.90, 0.88, 0.82), (0.93, 0.72, 0.14), (0.16, 0.34, 0.60))): m('nyblaase%d' % k, c, 0.45)
    m('hyrea', (0.95, 0.42, 0.06), 0.45); m('hyreb', (0.93, 0.70, 0.10), 0.45); m('hyrec', (0.15, 0.32, 0.24), 0.4); m('hyred', (0.12, 0.17, 0.28), 0.4); m('motorsv', (0.075, 0.08, 0.085), 0.7); m('motorhv', (0.86, 0.87, 0.87), 0.7); m('motorgr', (0.42, 0.45, 0.48), 0.6); m('alu', (0.62, 0.65, 0.67), 0.5); m('postrod', (0.72, 0.10, 0.08), 0.4); m('sandgul', (0.90, 0.68, 0.10), 0.3)
    m('markisea', (0.13, 0.31, 0.22), 0.12); m('markiseb', (0.84, 0.82, 0.74), 0.12); m('garnpose', (0.80, 0.83, 0.81), 0.3); m('kvitt', (0.92, 0.92, 0.89), 0.3); m('flaggr', (0.70, 0.07, 0.11), 0.2); m('flaggb', (0.03, 0.13, 0.33), 0.2)

VARER = [('vare%d' % k) for k in range(8)]; TAU_ = [('nytau%d' % k) for k in range(6)]; BLAASER = [('nyblaase%d' % k) for k in range(6)]


# ---------- what a tackle shop sells ----------
def taukveil(A, p, R, h, mt, ax=(0, 0, 1), n=5):
    """a new coil of rope as it comes from the rope walk: wound tight, a hole in the middle"""
    p = V(p); s, u, d = frame_of(V(ax)); pr = [(R * 0.46, h * 0.12), (R * 0.44, h * 0.9), (R * 0.55, h)]; pr = pr + [(R * 0.93, h)] + [(R * (1.0 if k % 2 else 0.965), h * (1 - (k + 0.5) / (2 * n))) for k in range(2 * n)] + [(R * 0.93, 0.0)]
    rings(A, [[p + d * z + (s * math.cos(a) + u * math.sin(a)) * r for a in [2 * math.pi * k / 14 for k in range(14)]] for r, z in pr], lambda i, k: C['mork'] if i < 1 else mt, False, False)

def tautrommel(A, x, y, R, b, a, mt, z=None):
    """a wooden reel of rope on its rims, its axle along a"""
    z = Q if z is None else z; c = V((x, y, z + R)); u = V((math.cos(a), math.sin(a), 0)); s, w, d = frame_of(u); P = lambda t, r: [c + u * t + (s * math.cos(q) + w * math.sin(q)) * r for q in [2 * math.pi * k / 18 for k in range(18)]]
    for g in (-1, 1): acyl(A, c + u * (g * b / 2 - 0.022), c + u * (g * b / 2 + 0.022), R, lambda q: C['paller'], 18); acyl(A, c + u * (g * (b / 2 + 0.02)), c + u * (g * (b / 2 + 0.03)), 0.07, lambda q: C['mork'], 8); [obox(A, c + u * (g * (b / 2 + 0.03)) + s * (R * q), u * 0.012, s * 0.05, w * (R * math.sqrt(max(0.05, 1 - q * q)) * 0.96), C['trev']) for q in (-0.55, 0.55)]
    n = 7; rings(A, [P(-b / 2 + 0.02 + (b - 0.04) * k / (2 * n), R * (0.76 if k % 2 else 0.735)) for k in range(2 * n + 1)], lambda i, k: mt, False, False)

def blaaseklase(A, p, n, rr, lett=False):
    """buoys hung up in a bunch by their eyes"""
    p = V(p)
    for k in range(n): a = 2.4 * k + rr.random(); r = rr.uniform(0.13, 0.21); c = p + V((math.cos(a) * r * 1.05, -abs(math.sin(a)) * r * 1.0 - 0.05, -0.32 - 0.27 * (k // 2) - rr.uniform(0, 0.1))); blaase(A, c, r, C[rr.choice(BLAASER)], C['blaaset'], (0.1 * math.cos(a), 0.0, 1), 9 if not lett else 7); tau(A, [c + up(1.2 * r), p], 0.009, C['tau_'], 3)

def hyre(A, p, u, ma, mb, bukse=True):
    """oilskins on their hanger: the jacket with its hood, the trousers under it; u the way across the shoulders"""
    p = V(p); u = V(u).normalized(); w = V((-u.y, u.x, 0)); el = lambda z, a, b, o=0.0: [p + u * (math.cos(q) * a) + w * (math.sin(q) * b + o) + up(z) for q in [2 * math.pi * k / 10 for k in range(10)]]
    if bukse: [rings(A, [el2 for el2 in [[p + u * (g * 0.115 + math.cos(q) * r) + w * (math.sin(q) * r * 0.75) + up(z) for q in [2 * math.pi * k / 7 for k in range(7)]] for z, r in ((-0.86, 0.12), (-1.25, 0.105), (-1.62, 0.11))]], lambda i, k: mb) for g in (-1, 1)]
    rings(A, [el(-0.04, 0.09, 0.06), el(-0.10, 0.21, 0.09), el(-0.45, 0.235, 0.115), el(-0.80, 0.26, 0.125), el(-0.92, 0.265, 0.12)], lambda i, k: ma); rings(A, [el(0.12, 0.05, 0.05), el(0.07, 0.11, 0.09), el(-0.06, 0.12, 0.10)], lambda i, k: ma)
    for g in (-1, 1): acyl(A, p + u * (g * 0.20) + up(-0.13), p + u * (g * 0.31) + w * -0.03 + up(-0.72), 0.075, lambda z: ma, 7, r1=0.062)
    A.poly([p + w * -0.128 + u * g_ + up(z) for g_, z in ((-0.02, -0.12), (0.02, -0.12), (0.02, -0.9), (-0.02, -0.9))], C['kvitt'], -w); tau(A, [p + up(0.13), p + up(0.27)], 0.008, C['galvd'], 3)

def paahengs(A, c, f, mc, s=1.0, band=None):
    """an outboard motor hung on its bracket at c; f the way forward"""
    c = V(c); f = V(f).normalized(); v = V((-f.y, f.x, 0)); o = c - f * (0.16 * s); R = lambda z, l, w, d=0.0: [o + f * (x * l * s + d * s) + v * (y * w * s) + up(z * s) for x, y in ((1, 0.5), (0.62, 1), (-0.62, 1), (-1, 0.5), (-1, -0.5), (-0.62, -1), (0.62, -1), (1, -0.5))]
    rings(A, [R(0.02, 0.20, 0.115), R(0.07, 0.25, 0.145), R(0.17, 0.262, 0.15), R(0.21, 0.262, 0.15), R(0.38, 0.25, 0.145, -0.01), R(0.47, 0.19, 0.11, -0.03), R(0.50, 0.09, 0.05, -0.05)], lambda i, k: (band or mc) if i == 2 else mc); g = C['motorsv']
    obox(A, o + up(-0.24 * s), f * (0.085 * s), v * (0.045 * s), up(0.27 * s), g, ('+z',)); obox(A, o + up(-0.52 * s) - f * (0.05 * s), f * (0.17 * s), v * (0.085 * s), up(0.010 * s), g); obox(A, o + up(-0.62 * s), f * (0.06 * s), v * (0.03 * s), up(0.11 * s), g, ('+z',))
    acyl(A, o + up(-0.74 * s) - f * (0.17 * s), o + up(-0.74 * s) + f * (0.15 * s), 0.055 * s, lambda z: g, 8, r1=0.02 * s); obox(A, o + up(-0.87 * s) - f * (0.03 * s), f * (0.06 * s), v * (0.008 * s), up(0.09 * s), g)
    for k in range(3): a = 2 * math.pi * k / 3 + 0.3; q = v * math.cos(a) + up(math.sin(a)); w = f.cross(q); p = o + up(-0.74 * s) - f * (0.20 * s); A.poly([p, p + q * (0.09 * s) + w * (0.05 * s), p + q * (0.14 * s), p + q * (0.09 * s) - w * (0.05 * s)], C['motorgr'], -f)
    obox(A, c + up(-0.05 * s), f * (0.05 * s), v * (0.09 * s), up(0.09 * s), g)

def motorstativ(A, x, y, a, motors):
    """outboards for sale in a row on their stand, facing a"""
    f = V((math.cos(a), math.sin(a), 0)); v = V((-f.y, f.x, 0)); n = len(motors); W_ = 0.62 * n; o = V((x, y, Q)); beam(A, o - v * W_ / 2 + up(0.98), o + v * W_ / 2 + up(0.98), 0.05, 0.24, C['trev'])
    for g in (-W_ / 2 + 0.12, W_ / 2 - 0.12): beam(A, o + v * g + f * 0.45 + up(0.02), o + v * g + up(1.05), 0.06, 0.06, C['galvd']); beam(A, o + v * g - f * 0.40 + up(0.02), o + v * g + up(1.05), 0.06, 0.06, C['galvd']); beam(A, o + v * g + f * 0.33 + up(0.28), o + v * g - f * 0.28 + up(0.28), 0.04, 0.04, C['galvd'])
    for k, (mc, s, bd) in enumerate(motors): paahengs(A, o + v * (-W_ / 2 + 0.62 * (k + 0.5)) + up(1.10) - f * 0.03, f, C[mc], s, C[bd] if bd else None)

def garnballe(A, x, y, a, rr, z=None, mt=None):
    """a net as it comes from the maker: baled in white plastic, strapped, the mesh showing through at the end"""
    z = Q if z is None else z; u = V((math.cos(a), math.sin(a), 0)); v = V((-u.y, u.x, 0)); c = V((x, y, z)); l, b, h = 0.48, 0.32, 0.42
    R = lambda t, q: [c + u * t + v * (yy * b * q) + up(h * zz) for yy, zz in ((-0.8, 0.02), (-1, 0.2), (-1.02, 0.7), (-0.75, 0.98 * q), (0.75, 1.0 * q), (1.03, 0.7), (1, 0.2), (0.8, 0.02))]
    rings(A, [R(-l, 0.9), R(-l + 0.06, 1.0), R(-0.1, 1.05), R(0.12, 1.04), R(l - 0.06, 1.0), R(l, 0.9)], lambda i, k: C['garnpose']); mt = mt or C[rr.choice(('vare2', 'vare4', 'vare5'))]
    for t in (-0.22, 0.22): obox(A, c + u * t + up(h * 0.53), u * 0.012, v * (b * 1.06), up(h * 0.52), mt, ('-z',))
    A.poly([c - u * (l + 0.004) + v * (yy * b * 0.5) + up(h * zz) for yy, zz in ((-1, 0.3), (1, 0.3), (1, 0.75), (-1, 0.75))], C['skriv'], -u)

def fiskestang(A, p, q, mt):
    p, q = V(p), V(q); d = q - p; tau(A, [p, p + d * 0.28], 0.013, C['mork'], 4); tau(A, [p + d * 0.28, p + d * 0.7 + V((0, 0, 0.0)), q], 0.006, mt, 3); acyl(A, p + d * 0.16 + V((-0.03, -0.05, 0)), p + d * 0.16 + V((0.03, -0.05, 0)), 0.04, lambda z: C['alu'], 7)


# ---------- the shop windows ----------
def butikkrom(A, w, a, c, z0, zt, d, rr, h=None, hyller=True):
    """the lit room behind a shop window or a door: walls, floor, ceiling, a lamp, shelves with goods along the back wall"""
    P = w.P; h = h or zt - z0 - 0.12
    A.poly([P(a, z0, -d), P(c, z0, -d), P(c, zt, -d), P(a, zt, -d)], C['butikkvegg'], w.n); A.poly([P(a, z0, 0), P(a, z0, -d), P(a, zt, -d), P(a, zt, 0)], C['butikkvegg'], w.u); A.poly([P(c, z0, 0), P(c, z0, -d), P(c, zt, -d), P(c, zt, 0)], C['butikkvegg'], -w.u)
    A.poly([P(a, z0 + 0.002, 0), P(c, z0 + 0.002, 0), P(c, z0 + 0.002, -d), P(a, z0 + 0.002, -d)], C['butikkgolv'], (0, 0, 1)); A.poly([P(a, zt, 0), P(c, zt, 0), P(c, zt, -d), P(a, zt, -d)], C['butikktak'], (0, 0, -1)); w.box(A, a + 0.3, c - 0.3, zt - 0.07, zt - 0.02, -d * 0.62, -d * 0.62 + 0.16, C['lampe'], ('+z',))
    if not hyller: return
    nn = max(2, round(h / 0.52)); gap = h / nn
    for i in range(nn):
        zz = z0 + gap * i + 0.05; w.box(A, a + 0.02, c - 0.02, zz - 0.03, zz, -d + 0.01, -d + 0.36, C['hylle'], ('+y',)); x = a + 0.08
        while x < c - 0.2:
            bw = rr.uniform(0.10, 0.34); hh = rr.uniform(0.35, 0.86) * (gap - 0.08); t = rr.random(); mt = C[rr.choice(VARER)]; bw = min(bw, c - 0.05 - x)
            if t < 0.14: taukveil(A, P(x + 0.13, zz, -d + 0.19), 0.125, min(0.2, gap * 0.4), C[rr.choice(TAU_)], n=2); bw = 0.27
            elif t < 0.92: n = rr.choice((1, 2, 3)); [w.box(A, x + bw * q / n + 0.004, x + bw * (q + 1) / n - 0.004, zz, zz + hh * (1 if q % 2 else 0.94), -d + 0.06, -d + 0.32, mt, ('+y', '-z')) for q in range(n)]
            x += bw + rr.uniform(0.01, 0.05)

def varevindu(A, w, s, z, b, h, rr, ruter=(4, 1), tema='blandet', d=1.7, mo=None, mr=None, omr=0.1, hyller=True):
    """a shop window with its room behind it and the window's own show in front (tema); no glass is drawn (what stands inside is what one should
    see), only its bars. The wall has its hole there (hus, op 'x')"""
    mo = mo or C['hvitk']; mr = mr or C['ramme']; a, c = s - b / 2, s + b / 2; z0, z1 = Q + z, Q + z + h; P = w.P; butikkrom(A, w, a, c, z0, z1 + 0.12, d, rr, h, hyller)
    k = tema
    if k == 'hyre':
        tau(A, [P(a + 0.1, z1 - 0.22, -0.72), P(c - 0.1, z1 - 0.22, -0.72)], 0.018, C['galv'], 6); n = max(3, round((b - 0.5) / 0.6))
        for i in range(n): hyre(A, P(a + 0.4 + (b - 0.8) * i / max(1, n - 1), z1 - 0.50, -0.72), w.u * 1.0 + w.n * 0.25, C[('hyrea', 'hyreb', 'hyrea', 'hyrec', 'hyred')[i % 5]], C[('hyrea', 'hyreb', 'hyred', 'hyrec', 'hyred')[i % 5]], h > 2.1)
    elif k == 'tau':
        x = a + 0.35
        while x < c - 0.25: R_ = rr.uniform(0.20, 0.27); n = rr.choice((1, 2, 3)); mt = [C[rr.choice(TAU_)] for _ in range(n)]; [taukveil(A, P(x, z0 + 0.19 * q, -0.55), R_, 0.18, mt[q], n=3) for q in range(n)]; x += 2 * R_ + 0.08
    elif k == 'blaaser':
        for i in range(max(4, round(b / 0.33))): r = rr.uniform(0.15, 0.24); blaase(A, P(min(c - r, max(a + r, a + 0.22 + 0.33 * i)), z0 + r + (0.30 if i % 3 == 1 else 0.0), -0.42 - 0.24 * (i % 2)), r, C[rr.choice(BLAASER)], C['blaaset'], (rr.uniform(-0.5, 0.5), rr.uniform(-0.6, 0.0), 1), 9)
        x = a + 0.4
        while x < c - 0.3: blaaseklase(A, P(x, z1 - 0.06, -0.55), 3, rr, True); x += 0.95
    elif k == 'stenger':
        n = round((b - 0.4) / 0.24)
        for i in range(n): x = a + 0.2 + (b - 0.4) * i / max(1, n - 1); fiskestang(A, P(x, z0 + 0.02, -0.62), P(x + rr.uniform(-0.06, 0.06), z1 - 0.14, -0.86), C[rr.choice(('vare0', 'vare6', 'vare2'))])
        for i in range(round(b / 0.5)): x = a + 0.3 + 0.5 * i; w.box(A, x - 0.16, x + 0.16, z0, z0 + rr.uniform(0.14, 0.3), -0.5, -0.24, C[rr.choice(VARER)], ('-z',))
    elif k == 'motor':
        n = max(2, round((b - 0.4) / 0.8)); beam(A, P(a + 0.1, z0 + 0.96, -0.62), P(c - 0.1, z0 + 0.96, -0.62), 0.05, 0.22, C['trev']); [beam(A, P(x, z0, -0.62), P(x, z0 + 0.9, -0.62), 0.07, 0.07, C['galvd'], (0, 1, 0)) for x in (a + 0.2, c - 0.2)]
        for i in range(n): paahengs(A, P(a + 0.5 + (b - 1.0) * i / max(1, n - 1), z0 + 1.08, -0.62), -w.n + w.u * 0.35, C[('motorsv', 'motorhv', 'motorgr')[i % 3]], (1.0, 0.86, 1.1)[i % 3], C[('vare0', 'vare2', 'vare5')[i % 3]])
    else:
        x = a + 0.3
        while x < c - 0.3:
            t = rr.random()
            if t < 0.35: taukveil(A, P(x, z0, -0.5), 0.23, 0.2, C[rr.choice(TAU_)], n=3); taukveil(A, P(x, z0 + 0.2, -0.5), 0.21, 0.18, C[rr.choice(TAU_)], n=3); x += 0.55
            elif t < 0.6: blaase(A, P(x, z0 + 0.22, -0.5), 0.21, C[rr.choice(BLAASER)], C['blaaset'], (0.3, -0.3, 1), 9); x += 0.5
            elif t < 0.8: [w.box(A, x - 0.2, x + 0.2, z0 + 0.17 * q, z0 + 0.17 * (q + 1) - 0.01, -0.66 + 0.03 * q, -0.34, C[('kasseb', 'kasser', 'karg')[q % 3]], ('-z',)) for q in range(3)]; x += 0.55
            else: tonne(A, tuple(P(x, z0, -0.52)), C['tonne_'], C['tonnej'], 0.55, 0.2, 10); x += 0.55
    # its frame, the bars, the sill
    if omr:
        for x0, x1, q0, q1 in ((a - omr, a, z0 - 0.03, z1 + omr), (c, c + omr, z0 - 0.03, z1 + omr), (a, c, z1, z1 + omr)): w.box(A, x0, x1, q0, q1, 0.0, 0.05, mo, ('+y',))
        w.box(A, a - omr - 0.03, c + omr + 0.03, z0 - 0.09, z0 - 0.02, 0.0, 0.12, mo, ('+y',)); w.box(A, a - omr - 0.02, c + omr + 0.02, z1 + omr, z1 + omr + 0.035, 0.0, 0.1, mo, ('+y',))
    f = 0.055; karm(A, w, a, c, z0, z1, 0.02, -0.09, mr); [w.box(A, x0, x1, q0, q1, -0.07, -0.01, mr) for x0, x1, q0, q1 in ((a, a + f, z0, z1), (c - f, c, z0, z1), (a + f, c - f, z0, z0 + f), (a + f, c - f, z1 - f, z1))]; sp = 0.045 if ruter[0] <= 4 else 0.03
    for i in range(1, ruter[0]): x = a + b * i / ruter[0]; w.box(A, x - sp / 2, x + sp / 2, z0 + f, z1 - f, -0.065, -0.012, mr)
    for j in range(1, ruter[1]): y = z0 + h * j / ruter[1]; w.box(A, a + f, c - f, y - sp / 2, y + sp / 2, -0.06, -0.016, mr)

def butikkdor(A, w, s, z, b, h, mt, mo, rr, rute=0.62, omr=0.1, glass=False):
    """the shop's double doors, a pane in each (glass: glass from top to bottom), the light behind them, the opening hours on a card"""
    a, c = s - b / 2, s + b / 2; z0, z1 = Q + z, Q + z + h; butikkrom(A, w, a - 0.6, c + 0.6, z0, z1 + 0.3, 2.6, rr, h); karm(A, w, a, c, z0, z1, 0.03, -0.12, mo); w.pl(A, a - 0.7, a, z0, z1 + 0.35, -0.121, C['butikkvegg']); w.pl(A, c, c + 0.7, z0, z1 + 0.35, -0.121, C['butikkvegg']); w.box(A, a + 0.15, a + b * 0.62, z0, z0 + 0.95, -1.75, -1.25, C['hylle']); w.box(A, a + 0.35, a + 0.75, z0 + 0.95, z0 + 1.2, -1.65, -1.35, C['vare6'])
    for i in range(2):
        x0, x1 = a + b / 2 * i, a + b / 2 * (i + 1); st = 0.075 if glass else 0.13; zr = z0 + (0.10 if glass else h * (1 - rute) - 0.05)
        for p0, p1, q0, q1 in ((x0 + 0.006, x0 + st, z0, z1), (x1 - st, x1 - 0.006, z0, z1), (x0 + st, x1 - st, z1 - st, z1), (x0 + st, x1 - st, z0, zr)): w.box(A, p0, p1, q0 + 0.01, q1 - 0.006, -0.075, -0.03, mt)
        if not glass: w.box(A, x0 + st + 0.05, x1 - st - 0.05, z0 + 0.16, zr - 0.1, -0.034, -0.02, mt, ('+y',)); y = (zr + z1 - st) / 2; w.box(A, x0 + st, x1 - st, y - 0.016, y + 0.016, -0.065, -0.03, mt)
        g = x1 - st / 2 if i == 0 else x0 + st / 2; w.box(A, g - 0.015, g + 0.015, z0 + 0.92, z0 + (1.5 if glass else 1.12), 0.0, 0.03, C['galv'])
    w.box(A, a + b * 0.60, a + b * 0.60 + 0.26, z0 + h * 0.60, z0 + h * 0.60 + 0.36, -0.03, -0.022, C['skriv'])
    if omr: [w.box(A, x0, x1, q0, q1, 0.0, 0.06, mo, ('+y',)) for x0, x1, q0, q1 in ((a - omr, a, z0, z1 + omr), (c, c + omr, z0, z1 + omr), (a, c, z1, z1 + omr))]; w.box(A, a - omr - 0.04, c + omr + 0.04, z1 + omr, z1 + omr + 0.05, 0.0, 0.14, mo, ('+y',))
    if z > 0.1:
        for k in range(round(z / 0.17)): w.box(A, a - 0.5, c + 0.5, Q, z0 - 0.17 * k - 0.005, 0.0, 0.55 + 0.30 * k, C['betl'], ('+y', '-z'))

def markise(A, w, s, z, b, ut_, fall, ma, mb, rr):
    """an awning over a shop window: striped canvas on its arms, the flap in front"""
    n = 2 * round(b / 0.36 / 2) + 1; P = w.P
    for k in range(n):
        x0, x1 = s - b / 2 + b * k / n, s - b / 2 + b * (k + 1) / n; mt = ma if k % 2 == 0 else mb; r = [(0.0, z), (ut_ * 0.5, z - fall * 0.5 - 0.035), (ut_, z - fall)]
        for (o0, z0), (o1, z1) in zip(r, r[1:]): A.poly([P(x0, Q + z0, o0), P(x1, Q + z0, o0), P(x1, Q + z1, o1), P(x0, Q + z1, o1)], mt, (0, 0, 1)); A.poly([P(x0, Q + z0 - 0.012, o0), P(x1, Q + z0 - 0.012, o0), P(x1, Q + z1 - 0.012, o1), P(x0, Q + z1 - 0.012, o1)], mt, (0, 0, -1))
        d = 0.15 + 0.035 * (k % 2); A.poly([P(x0, Q + z - fall, ut_), P(x1, Q + z - fall, ut_), P(x1, Q + z - fall - d, ut_ + 0.01), P((x0 + x1) / 2, Q + z - fall - d - 0.04, ut_ + 0.01), P(x0, Q + z - fall - d, ut_ + 0.01)], mt, w.n)
    for x in (s - b / 2 + 0.05, s + b / 2 - 0.05): tau(A, [P(x, Q + z - fall - 0.35, 0.03), P(x, Q + z - fall, ut_ - 0.02)], 0.014, C['galvd'], 4)
    tau(A, [P(s - b / 2, Q + z - fall, ut_), P(s + b / 2, Q + z - fall, ut_)], 0.018, C['galvd'], 5)

def benk(A, w, s, l, o=0.42, mt=None):
    mt = mt or C['groennp']
    for q in (0.0, 0.13, 0.26): w.box(A, s - l / 2, s + l / 2, Q + 0.44, Q + 0.475, o - 0.26 + q, o - 0.26 + q + 0.11, mt)
    for q in (0.62, 0.78): w.box(A, s - l / 2, s + l / 2, Q + q, Q + q + 0.11, o - 0.33, o - 0.30, mt)
    for x in (s - l / 2 + 0.2, s + l / 2 - 0.2): w.box(A, x - 0.03, x + 0.03, Q, Q + 0.44, o - 0.26, o + 0.1, C['svart']); w.box(A, x - 0.03, x + 0.03, Q + 0.44, Q + 0.9, o - 0.34, o - 0.29, C['svart'])

def postkasse(A, w, s, z=1.0):
    w.box(A, s - 0.19, s + 0.19, Q + z, Q + z + 0.52, 0.0, 0.26, C['postrod'], ('+y',)); w.box(A, s - 0.21, s + 0.21, Q + z + 0.52, Q + z + 0.56, 0.0, 0.29, C['postrod'], ('+y',)); w.box(A, s - 0.13, s + 0.13, Q + z + 0.40, Q + z + 0.425, 0.26, 0.263, C['svart'], ('+y',)); w.box(A, s - 0.09, s + 0.09, Q + z + 0.13, Q + z + 0.29, 0.26, 0.264, C['kvitt'], ('+y',))

def oppslag(A, w, s, z, b, h, rr):
    """the notice board every shop has: papers, one of them loose at a corner"""
    w.box(A, s - b / 2, s + b / 2, Q + z, Q + z + h, 0.0, 0.05, C['hylle'], ('+y',)); [w.box(A, x0, x1, q0, q1, 0.0, 0.08, C['hvitk'], ('+y',)) for x0, x1, q0, q1 in ((s - b / 2 - 0.05, s - b / 2, Q + z - 0.05, Q + z + h + 0.05), (s + b / 2, s + b / 2 + 0.05, Q + z - 0.05, Q + z + h + 0.05), (s - b / 2, s + b / 2, Q + z + h, Q + z + h + 0.05), (s - b / 2, s + b / 2, Q + z - 0.05, Q + z))]
    for k in range(round(b * h / 0.11)): x, y = s - b / 2 + 0.14 + (k * 0.29 % (b - 0.28)), Q + z + 0.18 + 0.32 * (k * 0.29 // (b - 0.28)); t = rr.uniform(-0.06, 0.06); q = 0.10; r = 0.14; A.poly([w.P(x - q + t * r, y - r - t * q, 0.056 + 0.002 * k), w.P(x + q + t * r, y - r + t * q, 0.056 + 0.002 * k), w.P(x + q - t * r, y + r + t * q, 0.056 + 0.002 * k), w.P(x - q - t * r, y + r - t * q, 0.056 + 0.002 * k)], C[rr.choice(('skriv', 'skriv', 'kvitt', 'vare1'))], w.n)

def flaggstang(A, x, y, h):
    """the pole with its line, no flag on it (the wind and the flag are the game's, steg 331)"""
    abox(A, x - 0.35, x + 0.35, y - 0.35, y + 0.35, Q, Q + 0.35, C['betl'], ('-z',)); acyl(A, (x, y, Q + 0.35), (x, y, Q + h), 0.085, lambda z: C['kvitt'], 9, r1=0.045); acyl(A, (x, y, Q + h), (x, y, Q + h + 0.14), 0.09, lambda z: C['bronse'], 8, r1=0.03); tau(A, [(x + 0.1, y, Q + 1.3), (x + 0.07, y, Q + h - 0.1)], 0.008, C['kvitt'], 3); obox(A, (x + 0.09, y, Q + 1.3), (0.02, 0, 0), (0, 0.012, 0), (0, 0, 0.12), C['galvd'])

def aaretonne(A, x, y, rr):
    """a barrel with oars, boat hooks and marker poles in it"""
    tonne(A, (x, y, Q), C['tonne_'], C['tonnej'], 0.8, 0.29, 14)
    for k in range(7):
        a = 2 * math.pi * k / 7 + rr.random(); p = V((x + math.cos(a) * 0.10, y + math.sin(a) * 0.10, Q + 0.15)); q = V((x + math.cos(a) * 0.34, y + math.sin(a) * 0.30, Q + rr.uniform(2.0, 2.7))); tau(A, [p, q], 0.02, C['endeved'] if k % 3 else C['vare5'], 5); d = (q - p).normalized()
        if k % 3: v = V((-math.sin(a), math.cos(a), 0)); obox(A, q + d * 0.2, d * 0.32, v * 0.065, d.cross(v) * 0.008, C['endeved'])
        else: obox(A, q + d * 0.02, V((0.11, 0, 0)), V((0, 0.004, 0)), V((0, 0, 0.09)), C['vare0'])

def strokasse(A, x, y, a):
    """the yellow box of grit by the road"""
    u = V((math.cos(a), math.sin(a), 0)); v = V((-u.y, u.x, 0)); c = V((x, y, Q)); rings(A, [[c + u * (p * 0.55) + v * (q * 0.36) + up(z) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (0.04, 0.55)], lambda i, k: C['sandgul']); A.poly([c + u * (p * 0.6) + v * (q * 0.41) + up(0.55 + (0.16 if q > 0 else 0.03)) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], C['sandgul'], (0, 0, 1)); obox(A, c + up(0.59), u * 0.6, v * 0.41, up(0.04), C['sandgul'])

def bukk_rekke(A, w, s0, s1, z, o, rr, hva):
    """a beam under the eaves with goods hanging from it: hva a list of ('b'uoys, 'h' oilskins, 't' rope, 'g' net floats)"""
    n = len(hva); tau(A, [w.P(s0, Q + z, o), w.P(s1, Q + z, o)], 0.02, C['galvd'], 5)
    for k, q in enumerate(hva):
        s = s0 + (s1 - s0) * (k + 0.5) / n; p = w.P(s, Q + z, o)
        if q == 'b': blaaseklase(A, p, rr.choice((3, 4, 5)), rr)
        elif q == 'h': c_ = rr.choice((('hyrea', 'hyrea'), ('hyreb', 'hyreb'), ('hyrec', 'hyrec'), ('hyrea', 'hyred'))); hyre(A, p + up(-0.28), w.u + w.n * 0.5, C[c_[0]], C[c_[1]], z > 2.2)
        elif q == 't':
            mt = C[rr.choice(TAU_)]
            for i in range(3): atorus(A, p + up(-0.34 - 0.02 * i) + w.n * (0.05 * (i - 1)), w.n, 0.27 - 0.012 * i, 0.028, lambda a: mt, 16, 5)
        elif q == 'g': [blaase(A, p + up(-0.18 - 0.17 * i), 0.085, C['nyblaase%d' % (3 if i % 2 else 4)], C['blaaset'], (0, 0, 1), 6) for i in range(6)]; tau(A, [p, p + up(-1.2)], 0.01, C['tau_'], 3)


# ---------- boats for sale ----------
def baathenger(x, y, a, rr, l=5.4, bm=2.05, side='gelhvit', stripe='vare2', motor=('motorsv', 'vare0'), slag='konsoll', k=0):
    """an open boat on its trailer, her motor tilted down at the stern; a the way her bow points. slag: 'konsoll' (a screen and a wheel), 'pram'
    (thwarts, aluminium), 'hytte' (a small wheelhouse)"""
    H = Acc('henger%d' % k); D_ = 0.92 if slag != 'pram' else 0.66; R_, st = skrog(H, l, bm, D_, 0.30, (C[side], C[stripe], C[side], C['gummi'] if slag != 'pram' else C['alu']), 14, 0.42, 0.86, 0.07, 0.20, (0.34, 0.02), 2.7, C['gelgraa'], C[side] if slag != 'pram' else C['alu']); zd = D_ - 0.42
    if slag == 'konsoll':
        abox(H, -0.30, 0.18, -0.42, 0.42, zd, zd + 0.72, C['gelhvit'], ('-z',)); H.poly([(0.20, -0.44, zd + 0.70), (0.20, 0.44, zd + 0.70), (-0.05, 0.38, zd + 1.12), (-0.05, -0.38, zd + 1.12)], C['ruteglass'], (1, 0, 0.6)); H.poly([(0.19, -0.44, zd + 0.70), (0.19, 0.44, zd + 0.70), (-0.06, 0.38, zd + 1.12), (-0.06, -0.38, zd + 1.12)], C['ruteglass'], (-1, 0, -0.6)); atorus(H, (-0.36, 0.0, zd + 0.68), (1, 0, 0.6), 0.17, 0.016, lambda q: C['svart'], 12, 4); abox(H, -1.25, -0.75, -0.5, 0.5, zd, zd + 0.45, C['gelhvit'], ('-z',)); abox(H, -1.25, -0.75, -0.48, 0.48, zd + 0.45, zd + 0.53, C['motorgr'])
        tau(H, [(l * 0.27, -bm * 0.34, D_ + 0.10), (l * 0.29, -bm * 0.32, D_ + 0.42), (l * 0.46, 0, D_ + 0.62), (l * 0.29, bm * 0.32, D_ + 0.42), (l * 0.27, bm * 0.34, D_ + 0.10)], 0.017, C['galv'], 5)
    elif slag == 'pram': [abox(H, q - 0.13, q + 0.13, -bm * 0.44, bm * 0.44, zd + 0.22, zd + 0.26, C['alu']) for q in (-l * 0.30, -0.1, l * 0.22)]
    else: styrhus(H, -0.75, 0.70, 0.72, zd, 1.72, C['gelhvit'], C['hvit'], 0.30, 1.0); tau(H, [(l * 0.27, -bm * 0.34, D_ + 0.10), (l * 0.29, -bm * 0.32, D_ + 0.42), (l * 0.46, 0, D_ + 0.62), (l * 0.29, bm * 0.32, D_ + 0.42), (l * 0.27, bm * 0.34, D_ + 0.10)], 0.017, C['galv'], 5)
    if motor: paahengs(H, (-l / 2 - 0.02, 0, D_ - 0.02), (1, 0, 0), C[motor[0]], 1.0 if slag != 'pram' else 0.8, C[motor[1]] if motor[1] else None)
    utM(H, sted(x, y, Q + 0.52, a)); T = Acc('hengerv%d' % k); g = C['galv']; X = sted(x, y, Q, a)
    for s in (-1, 1): beam(T, (-l * 0.42, s * 0.55, 0.48), (l * 0.30, s * 0.40, 0.48), 0.07, 0.09, g); beam(T, (l * 0.30, s * 0.40, 0.48), (l * 0.56, 0, 0.46), 0.07, 0.09, g); acyl(T, (-0.55, s * (bm / 2 - 0.13), 0.30), (-0.55, s * (bm / 2 + 0.05), 0.30), 0.30, lambda z: C['gummi'], 14); acyl(T, (-0.55, s * (bm / 2 + 0.03), 0.30), (-0.55, s * (bm / 2 + 0.06), 0.30), 0.17, lambda z: g, 10); T_ = [(-0.55 + math.cos(q) * 0.37, s * (bm / 2 - 0.04), 0.30 + math.sin(q) * 0.37) for q in [math.pi * i / 6 for i in range(7)]]; [obox(T, (V(p) + V(q)) / 2, (V(q) - V(p)) / 2, (0, 0.11, 0), (V(q) - V(p)).normalized().cross(V((0, 1, 0))) * 0.008, g) for p, q in zip(T_, T_[1:])]; abox(T, -l * 0.46, -l * 0.45, s * (bm / 2 - 0.28) - 0.12, s * (bm / 2 - 0.28) + 0.12, 0.40, 0.52, C['rodt'])
    for q in (-l * 0.40, -0.55, l * 0.28): beam(T, (q, -0.6, 0.47), (q, 0.6, 0.47), 0.07, 0.07, g); [obox(T, (q, s * 0.34, 0.57), (0.05, 0, 0), (0, 0.10, 0), (0, 0, 0.055), C['svart']) for s in (-1, 1)]
    beam(T, (-l * 0.45, -bm / 2 + 0.1, 0.46), (-l * 0.45, bm / 2 - 0.1, 0.46), 0.03, 0.13, C['kvitt']); beam(T, (l * 0.52, 0, 0.46), (l * 0.50, 0, 1.05), 0.06, 0.06, g); acyl(T, (l * 0.62, 0, 0.0), (l * 0.62, 0, 0.7), 0.028, lambda z: g, 6); beam(T, (l * 0.54, 0, 0.46), (l * 0.68, 0, 0.46), 0.07, 0.07, g); acyl(T, (l * 0.62, -0.04, 0.09), (l * 0.62, 0.04, 0.09), 0.09, lambda z: C['gummi'], 9); utM(T, X)
    c, s_ = abs(math.cos(a)), abs(math.sin(a)); hx, hy = (l / 2 + 0.3) * c + (bm / 2 + 0.1) * s_, (l / 2 + 0.3) * s_ + (bm / 2 + 0.1) * c; M.S.boks(x - hx, x + hx, y - hy, y + hy, Q, Q + (2.0 if slag != 'hytte' else 2.8))


# ---------- the old houses' parts ----------
def ark(A, w, s, b, z0, ze, rise, dyb, tones, tak, mv, rr, seed):
    """a dormer over the wall w at s: the gable with loft doors, its beam and its rope, a roof running back into the big one"""
    c = w.P(s, 0, 0.02); x, y = c.x, c.y; V_, zr = M.hus(x - b / 2, x + b / 2, y, y + dyb, ze, rise, 'y', 'staa', tones, tak, mv, {'f': []}, 'fhv', zb=z0, seed=seed, cc=0.2, oh=0.25, og=0.28); return V_['f'], zr

def aapen_dor(A, w, s, b, h, d, golv_, mt, mo, blad=True, rr=None):
    """a big doorway standing open, its leaves folded back on the wall, a dark room behind"""
    a, c = s - b / 2, s + b / 2; P = w.P; i = C['inne']; z1 = Q + h
    for q, g in ((a, 1), (c, -1)): A.poly([P(q, Q, 0), P(q, Q, -d), P(q, z1, -d), P(q, z1, 0)], i, w.u * g)
    A.poly([P(a, z1, 0), P(c, z1, 0), P(c, z1, -d), P(a, z1, -d)], i, (0, 0, -1)); A.poly([P(a, Q + 0.015, 0), P(c, Q + 0.015, 0), P(c, Q + 0.015, -d), P(a, Q + 0.015, -d)], golv_, (0, 0, 1)); A.poly([P(a, Q, -d), P(c, Q, -d), P(c, z1, -d), P(a, z1, -d)], C['mork'], w.n); w.box(A, s - 0.18, s + 0.18, z1 - 0.1, z1 - 0.04, -d * 0.5, -d * 0.5 + 0.4, C['lampe'])
    [w.box(A, x0, x1, q0, q1, 0.0, 0.06, mo, ('+y',)) for x0, x1, q0, q1 in ((a - 0.1, a, Q, z1 + 0.1), (c, c + 0.1, Q, z1 + 0.1), (a, c, z1, z1 + 0.1))]
    if blad:
        for q, g in ((a, -1), (c, 1)):
            c0, c1 = sorted((q + g * 0.10, q + g * (0.10 + b / 2))); n = round(b / 2 / 0.14)
            for k in range(n): w.box(A, c0 + (c1 - c0) * k / n + 0.004, c0 + (c1 - c0) * (k + 1) / n - 0.004, Q + 0.06, z1 - 0.03, 0.03, 0.08 + 0.005 * (k % 2), mt, ('+y',))
            for z in (0.4, h * 0.5, h - 0.45): w.box(A, c0, c1, Q + z, Q + z + 0.12, 0.08, 0.115, mt, ('+y',)); w.box(A, *sorted((q + g * 0.08, q + g * 0.7)), Q + z + 0.035, Q + z + 0.085, 0.115, 0.125, C['svart'], ('+y',))


# ---------- t: the old trading place ----------
def bygg_t():
    A = Acc('t_del'); G = Acc('t_varer'); T = M.S.T; rr = random.Random(51); hv = M.toner('hvitbord', (0.87, 0.865, 0.82), 5, 0.03, 0.18, 'malt', 0.10); ro = M.toner('rodbord', (0.49, 0.135, 0.095), 5, 0.07, 0.12, 'malt', 0.12); gr = M.toner('graabord', (0.50, 0.475, 0.435), 5, 0.12, 0.08, 'tre', 0.0)
    sk = m('skifertak', (0.30, 0.31, 0.325), 0.25, 'skifer', 0.04); bl = m('blikktak', (0.43, 0.27, 0.20), 0.2, 'blikk', 0.40); tg = m('teltak', (0.50, 0.23, 0.15), 0.15, 'takstein', 0.08); gd = m('gronndor', (0.12, 0.27, 0.20), 0.3, 'malt', 0.06); mo = m('moneblikk', (0.36, 0.37, 0.36), 0.25, 'jern', 0.15); w6 = (2, 3); tegl = m('tegl', (0.41, 0.20, 0.15), 0.1, 'betong', 0.10); hk = C['hvitk']
    # the shopkeeper's house: the shop below, the family's rooms above, the dormer with its hoist over the door
    x0, x1, y0, y1 = -20.6, -5.0, 10.6, 21.0; sd = 7.8; vin = [2.6, 13.0]
    Vm, zr = M.hus(x0, x1, y0, y1, 6.0, 4.5, 'x', 'staa', hv, ('plan', sk), hk, {'f': [('x', s, 0.72, 3.5, 1.85) for s in vin] + [('x', sd, 0.34, 1.7, 2.35), ('v', 5.5, 0.95, 0.85, 1.5, (2, 3)), ('v', 10.1, 0.95, 0.85, 1.5, (2, 3))] + [('v', s, 3.95, 1.05, 1.45, w6) for s in (1.7, 4.6, 7.8, 11.0, 13.9)], 'v': [('v', s, z, 1.0, 1.4, w6) for s in (2.2, 5.2, 8.2) for z in (1.0, 3.95)] + [('v', 5.2, 7.2, 0.95, 1.25, w6)], 'h': [('v', s, 3.95, 1.0, 1.4, w6) for s in (2.2, 8.2)] + [('v', 5.2, 7.2, 0.95, 1.25, w6), ('d', 6.4, 0.3, 0.95, 2.0, gd)], 'b': [('v', s, 3.95, 1.0, 1.4, w6) for s in (2.4, 5.6, 9.6, 13.0)] + [('v', 3.0, 1.0, 1.0, 1.4, w6), ('d', 7.6, 0.3, 1.0, 2.05, gd), ('v', 12.0, 1.0, 1.0, 1.4, w6)]},
        renne=C['galvd'], monne=mo, seed=81, sokkel=(0.34, C['steinm']), damp=0.80, rows=5, moss=0.12)
    f = Vm['f']; varevindu(G, f, vin[0], 0.72, 3.5, 1.85, rr, (5, 2), 'hyre'); varevindu(G, f, vin[1], 0.72, 3.5, 1.85, rr, (5, 2), 'tau'); butikkdor(A, f, sd, 0.34, 1.7, 2.35, gd, hk, rr)
    for s in vin: markise(A, f, s, 3.10, 3.9, 1.25, 0.62, C['markisea'], C['markiseb'], rr)
    f.box(A, 0.0, f.L, Q + 3.42, Q + 3.50, 0.0, 0.07, hk, ('+y',)); lystavle(A, f, sd, 3.18, 6.6, 0.62, 'FISKEUTSTYR', 0.56, hk, gd, 0.12); [f.box(A, sd + a - 0.05, sd + a + 0.05, Q + 3.18, Q + 3.8, 0.12, 0.14, gd, ('+y',)) for a in (-3.25, 3.25)]
    for s in (sd - 1.35, sd + 1.35): lampe(A, f, s, Q + 2.55, C['svart'], C['lampe'])
    fa, za = ark(A, f, sd, 3.4, 5.7, 8.3, 1.5, 5.2, hv, ('plan', sk), hk, rr, 82); M.loftsdor(A, fa, 1.7, 6.35, 1.4, 1.75, gd, hk); M.heisbom(A, x0 + sd, y0, Q + 9.0, 1.5)
    for s in (0.14, f.L - 0.14): nedlop(A, f, s, Q + 5.9, Q, C['galvd'], 0.1, 0.42)
    pipe(A, x0 + 3.6, (y0 + y1) / 2 + 0.5, zr - 0.9, zr + 1.0, 0.8, tegl, C['svart']); pipe(A, x1 - 3.4, (y0 + y1) / 2 + 0.5, zr - 0.9, zr + 1.0, 0.8, tegl, C['svart'])
    postkasse(A, f, 6.35, 1.05); w_ = Vm['v']; oppslag(A, w_, 9.55, 1.1, 1.1, 0.9, rr); tekst('GARN · TAUVERK · OLJEHYRE', 0.42, gd, tuple(w_.P(w_.L / 2, Q + 2.98, 0.06)), (math.pi / 2, 0, -math.pi / 2)); [skap(A, Vm['h'], 1.0, Q + 0.9, 0.6, 0.8, 0.22, C['galv'], C['svart'])]
    # the warehouse: red, its gable to the sea, a door on every floor under the beam
    a0, a1, b0, b1 = 0.4, 10.4, 10.6, 23.4; Vp, zp = M.hus(a0, a1, b0, b1, 6.3, 4.6, 'y', 'staa', ro, ('plan', tg), hk, {'f': [('x', 5.0, 0.0, 3.1, 2.8), ('v', 1.6, 1.15, 0.95, 1.15, w6), ('v', 8.4, 1.15, 0.95, 1.15, w6), ('v', 1.9, 4.05, 0.95, 1.15, w6), ('v', 8.1, 4.05, 0.95, 1.15, w6)], 'h': [('v', s, z, 0.95, 1.15, w6) for s in (2.0, 5.0, 8.0, 11.0) for z in (1.15, 4.05)], 'v': [('v', s, 4.05, 0.95, 1.15, w6) for s in (2.0, 11.0)], 'b': [('l', 5.0, 0.0, 2.8, 2.7, gd), ('v', 5.0, 4.05, 0.95, 1.15, w6)]}, renne=C['galvd'], monne=mo, seed=83, sokkel=(0.25, C['steinm']), damp=0.74, rows=6, moss=0.25)
    p = Vp['f']; aapen_dor(A, p, 5.0, 3.1, 2.8, 4.6, C['trev'], gd, hk); M.loftsdor(A, p, 5.0, 3.85, 1.5, 1.8, gd, hk); M.loftsdor(A, p, 5.0, 7.05, 1.3, 1.6, gd, hk); M.heisbom(A, a0 + 5.0, b0, Q + 9.5, 1.5); lystavle(A, p, 5.0, 6.02, 5.2, 0.56, 'SKIPSHANDEL', 0.50, hk, gd, 0.10); lampe(A, p, 5.0, Q + 3.05, C['svart'], C['lampe'])
    for k in range(4): taukveil(G, p.P(3.95 + 0.02 * k, Q + 0.02 + 0.24 * k, -1.3), 0.34, 0.24, C[TAU_[k]], n=3)
    [taukveil(G, p.P(4.75, Q + 0.02 + 0.24 * k, -1.7), 0.34, 0.24, C[TAU_[(k + 3) % 6]], n=3) for k in range(3)]; [garnballe(G, *tuple(p.P(6.1, 0, -1.6 - 0.7 * (k % 2)))[:2], 0.1, rr, Q + 0.02 + 0.43 * (k // 2)) for k in range(5)]; [tonne(G, tuple(p.P(5.4 + 0.55 * k, Q + 0.02, -3.0)), C['tonne_'], C['tonnej']) for k in range(2)]
    # the low link between them, open in front: the hand cart, the oars, empty barrels
    Vl, _ = M.hus(x1, a0, 13.2, 20.4, 2.9, 0, 'y', 'staa', gr, None, C['bjelke'], {'f': [('x', 2.7, 0.0, 4.4, 2.5)]}, vegger='fb', seed=84, damp=0.7); l_ = Vl['f']; aapen_dor(A, l_, 2.7, 4.4, 2.5, 3.6, C['trev'], None, C['bjelke'], False); R = Acc('t_pult'); takflate(R, (x1, 12.7, Q + 2.86), (a0, 12.7, Q + 2.86), (x1, 20.5, Q + 4.0), (a0, 20.5, Q + 4.0), 'bolge', bl, rr, C['mork'], rows=4); ut(R, M.takvaer(Q + 2.8, Q + 4.0, 9, 0.1)); beam(A, (x1, 12.72, Q + 2.8), (a0, 12.72, Q + 2.8), 0.03, 0.2, C['bjelke'])
    [tonne(G, tuple(l_.P(1.0 + 0.55 * k, Q + 0.02 + 0.74 * q, -1.0 - 0.1 * k)), C['tonne_'], C['tonnej']) for q in range(2) for k in range(3 - q)]; [tau(G, [l_.P(3.4 + 0.12 * k, Q + 0.1, -0.7), l_.P(3.5 + 0.12 * k, Q + 2.4, -1.5)], 0.022, C['endeved'], 5) for k in range(7)]; M.fat(G, *tuple(l_.P(4.5, 0, -1.2))[:2], C['fat'])
    # the shed by the east end, pots and a boat in front of it
    Vb, _ = M.hus(17.2, 23.8, 15.6, 22.0, 2.7, 1.5, 'x', 'staa', ro, ('bolge', bl), hk, {'f': [('l', 2.1, 0.0, 2.2, 2.2, gd), ('v', 4.8, 1.05, 1.1, 0.95, (3, 2))], 'v': [('v', 3.2, 1.05, 1.1, 0.95, (3, 2))]}, seed=85, moss=0.2)
    M.S.boks(x1, a0, 13.2, 20.4, Q, Q + 3.6)
    H = Acc('t_snu'); skrog(H, 5.0, 1.65, 0.6, 0.2, (C['hvitk'], C['groennp'], C['hvitk'], C['trev']), 10, hekk=0.06, keel=0.08, rake=0.22, sheer=(0.5, 0.35), full=2.0); utM(H, Matrix.Translation((21.6, 12.6, Q + 1.1)) @ Matrix.Rotation(0.08, 4, 'Z') @ Matrix.Rotation(math.pi, 4, 'X')); [lift_bukk(A, x, 12.6, math.pi / 2, C['trev']) for x in (20.3, 23.0)]
    # outside: what is put out in the morning and taken in at night, or is not
    benk(A, f, 10.35, 1.5); bukk_rekke(G, f, 4.55, 6.0, 3.02, 0.35, rr, 'bg'); aaretonne(G, x0 + 5.35, 9.75, rr)
    pall(G, (x0 + 1.6, 8.9, Q), 0.03, C['paller']); [taukveil(G, (x0 + 1.25 + 0.72 * (k % 2), 8.68 + 0.02 * k, Q + 0.145 + 0.25 * (k // 2)), 0.35, 0.25, C[TAU_[k % 6]], n=3) for k in range(5)]; pall(G, (x0 + 3.6, 8.8, Q), -0.05, C['paller']); [kasse(G, (x0 + 3.2 + 0.84 * (k % 2), 8.8, Q + 0.145 + 0.185 * (k // 2)), 0.02 * (k % 3 - 1), C['kasser' if k < 6 else 'kasseg']) for k in range(10)]
    [blaaseklase(G, p.P(s, Q + 3.5, 0.12), 4, rr) for s in (0.75, 9.25)]; M.teiner(T, 14.2, 13.4, 6, 0.06, rr, C['garn']); teine(T, (14.4, 11.3, Q), 0.35, C['rustj'], C['garn'], C['orange']); M.teiner(T, 15.7, 17.4, 4, -0.04, rr, C['garn']); garnhaug(T, (12.4, 16.2, Q), 1.2, 0.9, 0.7, rr, C['garn'], C['tau_'], C['flott'], 10, 3, 0.05, True)
    tautrommel(T, 11.9, 9.6, 0.62, 0.72, 0.5, C['nytau4']); tautrommel(T, 13.3, 9.2, 0.48, 0.62, 0.9, C['nytau1']); [garnballe(T, 2.0 + 1.1 * k, 9.7, 0.06 * k, rr) for k in range(2)]; garnballe(T, 2.5, 9.72, -0.05, rr, Q + 0.43)
    anker(T, 15.4, 9.4, 2.4); anker(T, 16.6, 9.8, 2.7); [M.fat(T, x, y, c) for x, y, c in ((24.6, 15.0, C['rustj']), (24.5, 15.8, C['fat']))]; flaggstang(A, -23.6, 12.4, 9.0); strokasse(T, -23.0, 16.4, 0.05); M.tralle(T, 8.7, 8.7, 2.2); kveil(T, (-1.4, 3.0, Q), 0.3, C['tau_'], 4, 0.022, rr, 2); M.slange(T, 18.6, 3.2, rr, C['rustj'])
    M.varebil(T, 14.6, 21.4, (0.60, 0.14, 0.12), 1); ut(A); ut(G); return dict(sign=[-26.6, -22.8, Q + 2.7, Q + 4.6, -8.2])


# ---------- u: the sea house ----------
def bygg_u():
    A = Acc('u_del'); G = Acc('u_varer'); T = M.S.T; rr = random.Random(52); ro = M.toner('rodbord', (0.52, 0.125, 0.085), 5, 0.06, 0.13, 'malt', 0.10); hv = M.toner('hvitbord', (0.86, 0.855, 0.81), 5, 0.03, 0.16, 'malt', 0.10); hk = C['hvitk']
    tg = m('teltak', (0.47, 0.215, 0.145), 0.15, 'takstein', 0.06); sk = m('skifertak', (0.30, 0.31, 0.325), 0.25, 'skifer', 0.04); mo = m('moneblikk', (0.36, 0.37, 0.36), 0.25, 'jern', 0.12); bd = m('blaador', (0.13, 0.27, 0.38), 0.3, 'malt', 0.05); w6 = (2, 3); tegl = m('tegl', (0.41, 0.20, 0.15), 0.1, 'betong', 0.10)
    # the sea house, three floors under its tiles, the hoist in the gable; below it is a shop now, glass where the boats' gear once went in
    x0, x1, y0, y1 = -22.0, -10.6, 10.4, 23.4; sd = 5.7
    Vm, zr = M.hus(x0, x1, y0, y1, 6.2, 5.1, 'y', 'staa', ro, ('plan', tg), hk, {'f': [('x', 2.35, 0.30, 3.2, 2.35), ('x', 9.05, 0.30, 3.2, 2.35), ('x', sd, 0.12, 1.8, 2.5)] + [('v', s, 4.05, 1.0, 1.35, w6) for s in (1.7, 3.7, 7.7, 9.7)], 'v': [('v', s, z, 1.0, 1.35, w6) for s in (1.8, 4.6, 8.2, 11.2) for z in (1.05, 4.05)], 'h': [('v', s, 4.35, 1.0, 1.2, w6) for s in (1.6, 11.2)], 'b': [('d', 3.0, 0.1, 1.0, 2.05, bd), ('v', 5.7, 4.05, 1.0, 1.35, w6), ('v', 8.4, 1.05, 1.0, 1.35, w6), ('v', 8.4, 4.05, 1.0, 1.35, w6), ('v', 3.0, 4.05, 1.0, 1.35, w6)]}, renne=C['galvd'], monne=mo, seed=86, sokkel=(0.12, C['betl']), damp=0.80, rows=6, moss=0.22)
    f = Vm['f']; varevindu(G, f, 2.35, 0.30, 3.2, 2.35, rr, (3, 1), 'hyre'); varevindu(G, f, 9.05, 0.30, 3.2, 2.35, rr, (3, 1), 'stenger'); butikkdor(A, f, sd, 0.12, 1.8, 2.5, bd, hk, rr, 0.62)
    M.loftsdor(A, f, sd, 3.95, 1.5, 1.75, bd, hk); M.loftsdor(A, f, sd, 7.0, 1.4, 1.7, bd, hk); M.heisbom(A, x0 + sd, y0, Q + 9.6, 1.6); lystavle(A, f, sd, 2.92, 7.6, 0.74, 'FISKEUTSTYR', 0.68, hk, bd, 0.10); [f.box(A, s - 0.10, s + 0.10, Q + 3.78, Q + 3.86, 0.08, 0.42, C['svart'], ('+y',)) or f.box(A, s - 0.08, s + 0.08, Q + 3.76, Q + 3.78, 0.2, 0.40, C['lampe']) for s in (3.0, 8.4)]
    for s in (0.14, f.L - 0.14): nedlop(A, f, s, Q + 6.1, Q, C['galvd'], 0.1, 0.42)
    # the long house beside it: shop windows in a row under a porch, and everything that hangs from its beam
    a0, a1, b0, b1 = x1, 12.6, 12.6, 22.0; fw = [3.0, 7.3, 15.2, 19.9]; Vl, zl = M.hus(a0, a1, b0, b1, 3.5, 3.6, 'x', 'staa', ro, ('plan', sk), hk, {'f': [('x', s, 0.55, 3.2, 1.95) for s in fw] + [('d', 11.2, 0.08, 1.1, 2.15, bd, (0.62, 0.9, 1.0))], 'h': [('v', 2.5, 1.0, 1.0, 1.3, w6), ('v', 6.9, 1.0, 1.0, 1.3, w6), ('v', 4.7, 4.1, 0.95, 1.2, w6)], 'b': [('v', s, 1.05, 1.0, 1.3, w6) for s in (3, 7, 11, 19)] + [('l', 15.0, 0.0, 2.4, 2.4, bd)]}, renne=C['galvd'], monne=mo, seed=87, sokkel=(0.30, C['sokkelgraa']), damp=0.86, rows=4, moss=0.1)
    l = Vl['f']; [varevindu(G, l, s, 0.55, 3.2, 1.95, rr, (3, 1), k) for s, k in zip(fw, ('tau', 'blaaser', 'motor', 'blandet'))]; pipe(A, a0 + 9.0, (b0 + b1) / 2 + 0.4, zl - 0.7, zl + 1.0, 0.75, tegl, C['svart'])
    R = Acc('u_sval'); o_ = 2.2; takflate(R, (a0 + 0.02, b0 - o_, Q + 2.86), (a1 + 0.2, b0 - o_, Q + 2.86), (a0 + 0.02, b0 - 0.05, Q + 3.42), (a1 + 0.2, b0 - 0.05, Q + 3.42), 'fals', m('falsgraa', (0.30, 0.32, 0.33), 0.3, 'plate', 0.03), rr, C['trev'], rows=1); ut(R, M.takvaer(Q + 2.8, Q + 3.4, 10, 0.05)); beam(A, (a0, b0 - o_ + 0.14, Q + 2.76), (a1 + 0.15, b0 - o_ + 0.14, Q + 2.76), 0.12, 0.16, hk); posts = [a0 + 0.12 + (a1 - a0) * k / 6 for k in range(7)]
    for k, x in enumerate(posts): beam(A, (x, b0 - o_ + 0.14, Q), (x, b0 - o_ + 0.14, Q + 2.7), 0.12, 0.12, hk, (0, 1, 0)); [beam(A, (x + g * 0.06, b0 - o_ + 0.14, Q + 2.25), (x + g * 0.42, b0 - o_ + 0.14, Q + 2.68), 0.07, 0.07, hk) for g in (-1, 1) if a0 < x + g * 0.42 < a1]
    bukk_rekke(G, l, 0.5, 7.5, 2.62, o_ - 0.55, rr, 'bbgtbhh'); bukk_rekke(G, l, 13.0, 22.6, 2.62, o_ - 0.55, rr, 'hhtgbbtbb'); golv(A, a0, a1, b0 - o_, b0, Q + 0.012, C['trev'], 1.6)
    lystavle(A, l, 11.2, 2.52, 2.6, 0.42, 'MOTOR', 0.36, bd, hk, 0.06); benk(A, l, 9.35, 1.0, mt=bd); oppslag(A, Vm['h'], 1.05, 1.0, 1.0, 1.1, rr); postkasse(A, l, 12.35, 1.0); aaretonne(G, a0 + 10.0, b0 - o_ + 0.55, rr)
    # on the deck: rope on reels, outboards on their stand, pots, boxes, the boats for sale at the east end
    for x, y, r_, b_, a_, c_ in ((-8.9, 8.9, 0.75, 0.8, 0.25, 'nytau0'), (-7.4, 8.6, 0.6, 0.72, 0.05, 'nytau2'), (-6.1, 8.9, 0.6, 0.72, -0.2, 'nytau1'), (-4.9, 8.5, 0.45, 0.6, 0.35, 'nytau4')): tautrommel(T, x, y, r_, b_, a_, C[c_])
    motorstativ(T, 4.3, 8.7, -math.pi / 2, [('motorsv', 1.0, 'vare0'), ('motorhv', 0.9, 'vare2'), ('motorsv', 1.12, 'vare5'), ('motorgr', 0.86, 'vare0'), ('motorhv', 1.1, 'vare0')]); pall(T, (-2.4, 8.7, Q), 0.05, C['paller']); [garnballe(T, -2.7 + 0.62 * (k % 2), 8.7, math.pi / 2 + 0.03 * k, rr, Q + 0.145 + 0.43 * (k // 2)) for k in range(4)]
    M.kassestabel(T, 8.4, 9.0, 0.05, 6, [C['kasseb'], C['kasseb'], C['kasseg']], rr); M.kassestabel(T, 10.2, 8.9, -0.04, 4, [C['karo'], C['kasser']], rr); M.teiner(T, 14.4, 20.6, 6, 0.04, rr, C['garn']); M.teiner(T, 16.4, 20.5, 5, -0.05, rr, C['garnb']); teine(T, (14.2, 18.4, Q), 0.2, C['orange'], C['garn'], C['orange'])
    baathenger(16.6, 13.6, -math.pi / 2 + 0.10, rr, 5.6, 2.1, 'gelhvit', 'vare2', ('motorsv', 'vare0'), 'konsoll', 1); baathenger(20.2, 13.8, -math.pi / 2 - 0.05, rr, 6.2, 2.3, 'gelhvit', 'vare6', ('motorhv', 'vare2'), 'hytte', 2); baathenger(23.7, 13.2, -math.pi / 2 + 0.06, rr, 4.6, 1.75, 'alu', 'alu', ('motorsv', None), 'pram', 3)
    B_ = Acc('u_cont'); M.container(B_, (18.6, 20.2, Q), 'x', 'contb'); ut(B_, veggvaer(Q, Q + 3, 0.84, 1.03)); M.S.boks(18.5, 24.8, 20.1, 22.8, Q, Q + 2.7); flaggstang(A, -24.6, 12.0, 9.5); [M.fat(T, x, y, c) for x, y, c in ((-23.3, 21.0, C['fat']), (-23.3, 21.8, C['rustj']))]; strokasse(T, -24.4, 17.0, math.pi / 2)
    kveil(T, (-15.2, 3.2, Q), 0.3, C['taub'], 4, 0.022, rr, 2); M.slange(T, 11.4, 3.2, rr, C['tau_']); [kasse(T, (-20.0 + 0.9 * k, 9.4, Q), 0.1 * k - 0.1, C['kasseb'], fill=None) for k in range(2)]; M.tralle(T, 12.2, 9.4, 1.0); ut(A); ut(G); return dict(sign=[-26.8, -23.0, Q + 2.7, Q + 4.6, -8.0])


# ---------- s: the shop of today ----------
def bygg_s():
    A = Acc('s_del'); G = Acc('s_varer'); T = M.S.T; rr = random.Random(53); mk = m('elementmork', (0.20, 0.225, 0.245), 0.35, 'jern', 0.01); fu = m('elementfuge', (0.12, 0.135, 0.145), 0.2); ak = m('aksent', (0.90, 0.36, 0.07), 0.4, 'jern', 0.01); st = m('staallys', (0.70, 0.72, 0.73), 0.35, 'jern', 0.012); tk = m('takgraa', (0.30, 0.32, 0.33), 0.25, 'plate', 0.02); pd = m('dorgraa', (0.72, 0.74, 0.75), 0.35); pr = m('profil', (0.13, 0.145, 0.155), 0.45)
    # the shop: dark panels, a glass front to the quay, a frame in the shop's own colour round the entrance, the letters on the wall over it
    x0, x1, y0, y1 = -24.6, -5.6, 10.6, 23.4; h = 6.6; fw = [2.55, 6.75, 15.75]; sd = 11.2
    Vm, zr = M.hus(x0, x1, y0, y1, h, 0, 'x', 'elem', [mk, fu], None, None, {'f': [('x', s, 0.12, 3.8, 3.0) for s in fw] + [('x', sd, 0.03, 3.4, 3.0)], 'v': [('x', 10.2, 0.12, 3.8, 3.0), ('v', 3.0, 4.3, 3.2, 1.0, (3, 1)), ('v', 7.6, 4.3, 3.2, 1.0, (3, 1))], 'b': [('l', 4.0, 0.0, 3.2, 3.4, pd), ('d', 7.6, 0.05, 1.0, 2.1, pd), ('v', 12.0, 4.3, 3.2, 1.0, (3, 1))]}, seed=91, cc=1.1, sokkel=(0.12, C['betl']), damp=0.88, lys=1.02, moss=0.0)
    f = Vm['f']; [varevindu(G, f, s, 0.12, 3.8, 3.0, rr, (3, 1), k, 2.6, pr, pr, 0.0) for s, k in zip(fw, ('hyre', 'blaaser', 'motor'))]; varevindu(G, Vm['v'], 10.2, 0.12, 3.8, 3.0, rr, (3, 1), 'stenger', 2.6, pr, pr, 0.0); butikkdor(A, f, sd, 0.03, 2.2, 2.45, pr, pr, rr, 0.8, 0.0, True)
    varevindu(G, f, sd - 1.4, 0.03, 0.58, 3.0, rr, (1, 1), 'ingen', 0.5, pr, pr, 0.0, False); varevindu(G, f, sd + 1.4, 0.03, 0.58, 3.0, rr, (1, 1), 'ingen', 0.5, pr, pr, 0.0, False); f.box(A, sd - 1.1, sd + 1.1, Q + 2.48, Q + 3.03, -0.08, -0.02, pr)
    for a_, b_, c_, d_ in ((sd - 2.15, sd - 1.75, 0, 4.1), (sd + 1.75, sd + 2.15, 0, 4.1), (sd - 1.75, sd + 1.75, 3.7, 4.1)): f.box(A, a_, b_, Q + c_, Q + d_, -0.05, 1.5, ak)
    f.box(A, sd - 0.7, sd + 0.7, Q + 3.62, Q + 3.70, 0.4, 0.9, C['lampe']); f.box(A, sd - 1.6, sd + 1.6, Q, Q + 0.02, 0.0, 1.6, C['svart'], ('-z',)); tekst('FISKEUTSTYR', 1.22, C['hvit'], tuple(f.P(6.6, Q + 5.15, 0.10)), (math.pi / 2, 0, 0), 0.05)
    [f.box(A, s - 0.05, s + 0.05, Q + 4.35, Q + 4.40, 0.0, 0.5, C['svart'], ('+y',)) or f.box(A, s - 0.14, s + 0.14, Q + 4.33, Q + 4.41, 0.42, 0.56, C['svart']) for s in (3.2, 6.6, 10.0)]
    M.flattak(x0, x1, y0, y1, Q + h, tk, mk, 0.5, 0.22, 92); M.takting(A, -18.0, 17.0, Q + h + 0.02, 1.6, 2.2, 1.0, 1)
    # the workshop: light steel, two doors, the one open with a boat in it
    a0, a1, b0, b1 = x1, 6.6, 11.6, 23.4; ds = 3.6; Vw, zw = M.hus(a0, a1, b0, b1, 5.8, 0, 'x', 'staal', [st], None, None, {'f': [('x', ds, 0.0, 4.4, 4.2), ('l', 9.3, 0.0, 3.6, 4.2, pd)], 'h': [('v', 2.6, 1.2, 2.4, 1.1, (2, 1)), ('v', 6.4, 1.2, 2.4, 1.1, (2, 1)), ('d', 9.8, 0.05, 1.0, 2.1, pd)], 'b': [('v', 6.0, 3.6, 3.2, 1.0, (3, 1))]}, vegger='fhb', seed=93, sokkel=(0.35, C['sokkelgraa']), damp=0.82, lys=1.03, moss=0.0, hjorne=ak); w_ = Vw['f']; rom(A, w_, ds, 4.4, 4.2, 9.0, ak); w_.box(A, ds - 2.36, ds + 2.36, Q + 4.2, Q + 4.4, -0.3, 0.12, ak); M.flattak(a0, a1, b0, b1, Q + 5.8, tk, st, 0.4, 0.2, 94)
    H = Acc('s_inne'); R_, _ = skrog(H, 7.0, 2.5, 1.35, 0.5, (C['bunnblaa'], C['hvit'], C['gelhvit'], C['gummi']), 12, 0.4, 0.84, 0.12, 0.18, (0.34, 0.04), 2.7, C['gelgraa']); styrhus(H, -0.6, 1.2, 0.85, 0.95, 1.7, C['gelhvit'], C['hvit'], mast=0.6); paahengs(H, (-3.52, 0, 1.3), (1, 0, 0), C['motorsv'], 1.1, C['vare0']); utM(H, sted(a0 + ds, 16.9, Q + 0.75, math.pi / 2)); paa_stotter(A, R_, sted(a0 + ds, 16.9, Q + 0.75, math.pi / 2), (0.2, 0.7))
    lystavle(A, w_, 6.1, 4.55, 8.6, 0.8, 'BÅTSALG · VERKSTED', 0.62, m('skiltmork', (0.10, 0.12, 0.14), 0.3), C['hvit'], 0.04); [lampe(A, w_, s, Q + 4.35, C['svart'], C['lampe']) for s in (0.7, 11.6)]; [acyl(A, w_.P(s, Q, 0.4), w_.P(s, Q + 1.0, 0.4), 0.08, lambda z: C['gul'], 9) for s in (ds - 2.6, ds + 2.6, 7.2, 11.4)]; nedlop(A, w_, 12.0, Q + 5.8, Q, C['galv'], 0.12, 0.12)
    # outside: the row of boats to the east, goods on pallets by the wall, a rack of rope, gas in its cage
    for k, (x, l_, bm, sd_, stp, mo_, sl) in enumerate(((10.2, 6.6, 2.4, 'gelhvit', 'vare6', ('motorsv', 'vare0'), 'hytte'), (13.7, 5.6, 2.1, 'gelhvit', 'vare0', ('motorhv', 'vare2'), 'konsoll'), (17.1, 5.9, 2.2, 'gelblaa', 'hvit', ('motorsv', 'vare5'), 'konsoll'), (20.4, 4.7, 1.8, 'alu', 'alu', ('motorsv', None), 'pram'), (23.5, 5.4, 2.0, 'gelgraa', 'vare5', ('motorgr', 'vare0'), 'konsoll'))): baathenger(x, 13.4 + 0.15 * (k % 2), -math.pi / 2 + 0.05 * (k % 3 - 1), rr, l_, bm, sd_, stp, mo_, sl, k)
    motorstativ(T, -7.9, 9.3, -math.pi / 2, [('motorsv', 1.0, 'vare0'), ('motorhv', 1.1, 'vare2'), ('motorgr', 0.9, 'vare5')]); [tautrommel(T, x, 9.2, r_, 0.74, a_, C[c_]) for x, r_, a_, c_ in ((-23.8, 0.66, 0.1, 'nytau0'), (-22.4, 0.66, -0.1, 'nytau2'), (-21.0, 0.5, 0.2, 'nytau1'))]; pall(T, (-19.2, 9.1, Q), 0.03, C['paller']); [garnballe(T, -19.5 + 0.62 * (k % 2), 9.1, math.pi / 2, rr, Q + 0.145 + 0.43 * (k // 2)) for k in range(4)]; M.kassestabel(T, -17.2, 9.2, 0.03, 6, [C['kasseb'], C['kasseg']], rr)
    B_ = Acc('s_cont'); M.container(B_, (9.4, 20.4, Q), 'x', 'conth'); M.container(B_, (16.2, 20.5, Q), 'x', 'contb'); ut(B_, veggvaer(Q, Q + 3, 0.86, 1.03)); M.S.boks(9.3, 22.4, 20.3, 23.1, Q, Q + 2.7); gassflasker(T, 7.4, 12.4); M.varebil(T, 25.4, 20.8, (0.88, 0.88, 0.88), 1); M.teiner(T, 7.6, 18.6, 5, 0.03, rr, C['garnb']); [M.palle(T, x, y, n, rr, a) for x, y, n, a in ((8.0, 9.0, 4, 0.04),)]
    for k, (x, c_) in enumerate(((-26.2, 'aksent'), (-26.2 + 32.6, 'aksent'), (26.3, 'aksent'))): y = 9.0; acyl(A, (x, y, Q), (x, y, Q + 4.6), 0.03, lambda z: C['galv'], 6, r1=0.018); acyl(A, (x, y, Q), (x, y, Q + 0.10), 0.28, lambda z: C['svart'], 10); P_ = [(0.0, 1.1), (0.02, 4.55), (0.35, 4.62), (0.62, 4.3), (0.70, 3.6), (0.62, 1.6)]; [A.poly([(x + 0.03 + a_, y + 0.03 * math.sin(z * 2) + g * 0.004, Q + z) for a_, z in P_], C[c_], (0, g, 0)) for g in (-1, 1)]
    kveil(T, (-3.0, 3.2, Q), 0.3, C['taub'], 4, 0.022, rr, 2); strokasse(T, 7.4, 22.0, math.pi / 2); ut(A); ut(G); return dict(sign=[1.4, 5.2, Q + 2.7, Q + 4.6, -4.2])


# ---------- n: Finnsnes, behind the town's quay (the frame, the footprint and the anchors the game has: 03-berths-naust.js SHOP_APRON) ----------
def bygg_n():
    A = Acc('n_del'); G = Acc('n_varer'); T = M.S.T; rr = random.Random(54); ma = M.toner('marine', (0.085, 0.175, 0.335), 5, 0.05, 0.2, 'malt', 0.03); hk = C['hvitk']; tk = m('takskifer', (0.17, 0.18, 0.19), 0.25, 'skifer', 0.02); st = m('staallys', (0.68, 0.70, 0.715), 0.35, 'jern', 0.012); tg = m('takgraa', (0.30, 0.32, 0.33), 0.25, 'plate', 0.02); pd = m('dorgraa', (0.72, 0.74, 0.75), 0.35); mo = m('moneblikk', (0.20, 0.21, 0.22), 0.25, 'jern', 0.05); w4 = (2, 2); mb = m('skiltblaa', (0.06, 0.13, 0.28), 0.35); fg = 0.45
    x0, x1, y0, y1 = -16.0, 4.0, 11.5, 23.5; fw = [2.35, 6.05, 13.0, 17.2]; sd = 9.6
    Vm, zr = M.hus(x0, x1, y0, y1, 6.7, 3.7, 'x', 'staa', ma, ('plan', tk), hk, {'f': [('x', s, 0.62, 3.3, 2.4) for s in fw] + [('x', sd, fg, 2.2, 2.45)] + [('v', s, 4.55, 1.25, 1.45, w4) for s in (1.6, 4.6, 7.6, 10.6, 13.6, 16.6, 18.8)], 'v': [('v', 3.0, 1.1, 1.5, 1.5, w4), ('v', 9.0, 1.1, 1.5, 1.5, w4), ('v', 6.0, 4.55, 1.25, 1.45, w4)], 'h': [('v', 6.0, 7.2, 1.25, 1.2, w4)], 'b': [('v', s, 4.55, 1.25, 1.45, w4) for s in (3, 7, 11, 15)] + [('v', 5, 1.2, 1.4, 1.4, w4), ('d', 10.6, 0.45, 1.0, 2.1, hk, None), ('v', 15, 1.2, 1.4, 1.4, w4)]}, renne=C['galvd'], monne=mo, seed=95, cc=0.22, sokkel=(fg, C['betl']), damp=0.90, lys=1.03, rows=5, moss=0.05)
    f = Vm['f']; [varevindu(G, f, s, 0.62, 3.3, 2.4, rr, (3, 1), k, 2.0) for s, k in zip(fw, ('hyre', 'stenger', 'tau', 'blaaser'))]; butikkdor(A, f, sd, fg, 2.2, 2.45, hk, hk, rr, 0.8, 0.1, True); f.box(A, sd - 1.9, sd + 1.9, Q, Q + fg, 0.0, 1.35, C['betl'], ('+y',)); f.box(A, sd - 2.3, sd + 2.3, Q, Q + fg / 2, 1.35, 1.7, C['betl'], ('+y',)); M.baldakin(A, f, sd - 1.9, sd + 1.9, Q + 3.02, 1.5, hk, C['galv'], False)
    lystavle(A, f, 9.8, 3.32, 13.6, 0.98, 'BÅT & FISKEUTSTYR', 0.86, C['hvit'], mb, 0.12); [f.box(A, 3.0, 16.6, Q + z, Q + z + 0.06, 0.0, 0.16, mb, ('+y',)) for z in (3.26, 4.30)]; w_ = Vm['v']; lystavle(A, w_, w_.L / 2, 6.55, 6.2, 0.82, 'FISKEUTSTYR', 0.70, C['hvit'], mb, 0.10); [f.box(A, s - 0.03, s + 0.03, Q + 4.40, Q + 4.44, 0.1, 0.62, C['svart'], ('+y',)) or f.box(A, s - 0.14, s + 0.14, Q + 4.37, Q + 4.45, 0.5, 0.66, C['svart']) for s in (3.1, 6.1, 9.1, 12.1, 15.1)]
    for s in (0.14,): nedlop(A, f, s, Q + 6.6, Q, C['galvd'], 0.1, 0.42)
    # the boat hall beside it, its door up, a boat in for service
    a0, a1, b0, b1 = 4.0, 16.0, 11.5, 25.5; ds = 6.6; Vh, zh = M.hus(a0, a1, b0, b1, 6.0, 1.7, 'y', 'staal', [st], ('fals', tg), hk, {'f': [('x', ds, 0.0, 5.0, 4.6), ('d', 10.9, 0.05, 1.0, 2.1, pd, (0.6, 0.7, 1.1), False)], 'h': [('v', s, 3.9, 2.4, 1.0, (3, 1)) for s in (3.0, 7.0, 11.0)] + [('d', 12.6, 0.05, 1.0, 2.1, pd)], 'b': [('v', 6.0, 3.9, 3.0, 1.0, (3, 1))]}, vegger='fhb', seed=96, sokkel=(0.40, C['sokkelgraa']), damp=0.84, lys=1.03, moss=0.0, renne=C['galv']); h_ = Vh['f']; rom(A, h_, ds, 5.0, 4.6, 10.5, mb)
    H = Acc('n_inne'); X_ = sted(a0 + ds, 17.4, Q + 0.8, math.pi / 2); R_, _ = skrog(H, 8.0, 2.8, 1.6, 0.6, (C['bunnrod'], C['hvit'], C['gelhvit'], C['gummi']), 12, 0.4, 0.84, 0.14, 0.18, (0.34, 0.04), 2.7, C['gelgraa']); styrhus(H, -0.6, 1.5, 1.0, 1.15, 1.8, C['gelhvit'], C['hvit'], mast=0.6); ror_propell(H, 8.0, 0.7, 0.4, C['bunnrod']); utM(H, X_); paa_stotter(A, R_, X_, (0.2, 0.7)); lystavle(A, h_, 6.0, 5.05, 8.4, 0.86, 'BÅTSALG · VERKSTED', 0.62, mb, C['hvit'], 0.08)
    [lampe(A, h_, s, Q + 4.75, C['svart'], C['lampe']) for s in (1.0, 11.2)]; [acyl(A, h_.P(s, Q, 0.4), h_.P(s, Q + 1.0, 0.4), 0.08, lambda z: C['gul'], 9) for s in (ds - 2.95, ds + 2.95)]; [nedlop(A, h_, s, Q + 5.9, Q, C['galv'], 0.12, 0.42) for s in (11.86,)]
    # goods along the wall and boats for sale; nothing stands on x -1.5 .. 6.5 nearer the quay than 9 m, the bunker tank's place
    pall(T, (-14.9, 10.2, Q), 0.02, C['paller']); [taukveil(T, (-15.25 + 0.72 * (k % 2), 10.2, Q + 0.145 + 0.25 * (k // 2)), 0.35, 0.25, C[TAU_[k % 6]], n=3) for k in range(5)]; M.kassestabel(T, -12.6, 10.3, 0.0, 5, [C['kasseb'], C['kasser']], rr); [tautrommel(T, x, 10.3, r_, 0.7, a_, C[c_]) for x, r_, a_, c_ in ((-3.6, 0.6, 0.1, 'nytau2'), (-2.3, 0.6, -0.15, 'nytau0'), (-1.1, 0.46, 0.2, 'nytau1'))]
    motorstativ(T, 1.6, 10.4, -math.pi / 2, [('motorsv', 1.0, 'vare0'), ('motorhv', 1.1, 'vare2'), ('motorsv', 0.9, 'vare5'), ('motorgr', 1.0, 'vare0')]); benk(A, f, 11.55, 1.1); postkasse(A, f, 7.95, 1.25)
    baathenger(-17.6, 14.8, -math.pi / 2 + 0.04, rr, 5.6, 2.1, 'gelhvit', 'vare2', ('motorsv', 'vare0'), 'konsoll', 1); baathenger(17.6, 15.4, -math.pi / 2 - 0.04, rr, 5.4, 2.0, 'gelhvit', 'vare0', ('motorhv', 'vare2'), 'konsoll', 2); M.teiner(T, 17.6, 21.4, 5, 0.04, rr, C['garnb']); strokasse(T, -18.2, 20.6, math.pi / 2); flaggstang(A, -18.3, 10.6, 9.0); M.palle(T, 17.8, 24.6, 4, rr, 0.03)
    ut(A); ut(G); return dict(sign=[-16.2, -12.4, Q + 2.7, Q + 4.6, -(11.5 - 2.5)])

def tun_n(fine):
    """the paved yard from the town quay's back edge round the houses"""
    A = Acc('tun'); x0, x1, y0, y1 = APRON; abox(A, x0, x1, y0, y1, -3.0, Q + 0.01, C['asf'], ('+z', '-z')); golv(A, x0, x1, y0, y1, Q + 0.012, C['asf'], 2.0 if fine else 9.0)
    if fine:
        abox(A, x0, x1, y1 - 0.25, y1, Q, Q + 0.15, C['betl'], ('-z',)); [abox(A, 16.6, 18.7, 12.4 + 2.9 * k, 12.52 + 2.9 * k, Q + 0.012, Q + 0.018, C['kvitt'], ('-z',)) for k in range(5)]
        for k, (gx, gy) in enumerate(((-9.0, 10.3), (12.4, 10.4))): abox(A, gx - 0.3, gx + 0.3, gy - 0.3, gy + 0.3, Q + 0.012, Q + 0.02, C['svart'], ('-z',)); [abox(A, gx - 0.27 + 0.11 * q, gx - 0.23 + 0.11 * q, gy - 0.27, gy + 0.27, Q + 0.02, Q + 0.026, C['galvd'], ('-z',)) for q in range(5)]
        for x, y in LP: acyl(A, (x, y, Q), (x, y, Q + 5.0), 0.07, lambda z: C['svart'], 8, r1=0.05); beam(A, (x, y, Q + 4.98), (x, y - 0.7, Q + 5.04), 0.05, 0.05, C['svart']); obox(A, (x, y - 0.6, Q + 4.99), (0.13, 0, 0), (0, 0.28, 0), (0, 0, 0.04), C['svart']); obox(A, (x, y - 0.6, Q + 4.945), (0.10, 0, 0), (0, 0.24, 0), (0, 0, 0.006), C['lampe'])
    ut(A, M.dekkvaer)


# ---------- the simple versions, from afar ----------
def enkel():
    A = Acc('enkel'); c = lambda k, rgb: m('e_' + k, rgb, 0.15); H = lambda *a: klump(A, *a)
    hv, ro, gr = c('hvit', (0.81, 0.805, 0.76)), c('rod', (0.47, 0.12, 0.085)), c('graa', (0.47, 0.45, 0.41)); sk, tg, bl = c('skifer', (0.29, 0.30, 0.31)), c('tegl', (0.44, 0.205, 0.14)), c('takrust', (0.41, 0.26, 0.20)); lys = c('vindu', (0.42, 0.36, 0.27))
    vin = lambda xs, z, b, h, y, mt=None: [abox(A, x - b / 2, x + b / 2, y - 0.03, y, Q + z, Q + z + h, mt or C['mork'], ('+y',)) for x in xs]
    def baat(x, y, l, b, ms): H_ = Acc('e_b'); skrog(H_, l, b, 0.92, 0.3, (ms, ms, ms, ms), 5, 0.3, 0.8, 0.1, 0.2, (0.34, 0.02), 2.6, C['gelgraa']); abox(H_, -0.6, 0.4, -0.45, 0.45, 0.5, 1.6, C['gelhvit'], ('-z',)); utM(H_, sted(x, y, Q + 0.5, -math.pi / 2))
    if LOOK == 't':
        H(-20.6, -5.0, 10.6, 21.0, 6.0, 4.5, 'x', hv, sk); H(-14.5, -11.1, 10.58, 15.8, 8.3, 1.5, 'y', hv, sk); H(0.4, 10.4, 10.6, 23.4, 6.3, 4.6, 'y', ro, tg); H(-5.0, 0.4, 13.2, 20.4, 3.3, 0, 'x', gr, bl); H(17.2, 23.8, 15.6, 22.0, 2.7, 1.5, 'x', ro, bl); vin((-18.0, -7.6), 0.72, 3.5, 1.85, 10.6, lys); vin((-19, -16, -12.8, -9.6, -6.7), 3.95, 1.05, 1.45, 10.6); vin((-12.8,), 0.34, 1.7, 2.35, 10.6); vin((5.4,), 0.0, 3.1, 2.8, 10.6); vin((2.3, 8.5), 4.05, 0.95, 1.15, 10.6); vin((5.4,), 3.85, 1.5, 1.8, 10.6, C['groennp']); [markise(A, Vegg((-20.6, 10.6), (-5.0, 10.6)), s, 3.10, 3.9, 1.25, 0.62, C['markisea'], C['markisea'], None) for s in (2.6, 13.0)]
    if LOOK == 'u':
        H(-22.0, -10.6, 10.4, 23.4, 6.2, 5.1, 'y', ro, tg); H(-10.6, 12.6, 12.6, 22.0, 3.5, 3.6, 'x', ro, sk); A.poly([(-10.6, 10.4, Q + 2.9), (12.8, 10.4, Q + 2.9), (12.8, 12.6, Q + 3.45), (-10.6, 12.6, Q + 3.45)], sk, (0, 0, 1)); vin((-19.65, -12.95), 0.3, 3.2, 2.35, 10.4, lys); vin((-16.3,), 0.12, 1.8, 2.5, 10.4); vin((-20.3, -18.3, -14.3, -12.3), 4.05, 1.0, 1.35, 10.4); vin((-7.6, -3.3, 4.6, 9.3), 0.55, 3.2, 1.95, 12.6, lys); abox(A, -20.1, -12.5, 10.28, 10.4, Q + 2.92, Q + 3.66, hv); [baat(x, 13.6, l, b, C[k]) for x, l, b, k in ((16.6, 5.6, 2.1, 'gelhvit'), (20.2, 6.2, 2.3, 'gelhvit'), (23.7, 4.6, 1.75, 'alu'))]; H(18.6, 24.7, 20.2, 22.7, 2.3, 0, 'x', C['contb'], C['contb'])
    if LOOK == 's':
        mk = c('mork', (0.19, 0.215, 0.235)); H(-24.6, -5.6, 10.6, 23.4, 6.8, 0, 'x', mk, mk); ly = c('lys', (0.68, 0.70, 0.71)); H(-5.6, 6.6, 11.6, 23.4, 5.9, 0, 'x', ly, ly); ak = c('aks', (0.88, 0.35, 0.07)); vin((-22.05, -17.85, -8.85), 0.12, 3.8, 3.0, 10.6, lys); [abox(A, -13.4 + a, -13.4 + b, 9.1, 10.6, Q + z, Q + h, ak) for a, b, z, h in ((-2.15, -1.75, 0, 4.1), (1.75, 2.15, 0, 4.1), (-2.15, 2.15, 3.7, 4.1))]; vin((-13.4,), 0, 3.4, 3.0, 10.6); vin((-2.0,), 0, 4.4, 4.2, 11.6); [baat(x, 13.4, l, b, C[k]) for x, l, b, k in ((10.2, 6.6, 2.4, 'gelhvit'), (13.7, 5.6, 2.1, 'gelhvit'), (17.1, 5.9, 2.2, 'gelblaa'), (20.4, 4.7, 1.8, 'alu'), (23.5, 5.4, 2.0, 'gelgraa'))]; H(9.4, 15.4, 20.4, 22.9, 2.3, 0, 'x', C['conth'], C['conth']); H(16.2, 22.2, 20.5, 23.0, 2.3, 0, 'x', C['contb'], C['contb'])
    if LOOK == 'n':
        ma = c('marine', (0.085, 0.175, 0.335)); H(-16.0, 4.0, 11.5, 23.5, 6.7, 3.7, 'x', ma, c('tak', (0.17, 0.18, 0.19))); H(4.0, 16.0, 11.5, 25.5, 6.0, 1.7, 'y', c('lys', (0.66, 0.68, 0.695)), c('takg', (0.30, 0.32, 0.33))); vin((-13.65, -9.95, -3.0, 1.2), 0.62, 3.3, 2.4, 11.5, lys); vin((-6.4,), 0.45, 2.2, 2.45, 11.5); vin((-14.4, -11.4, -8.4, -5.4, -2.4, 0.6, 2.8), 4.55, 1.25, 1.45, 11.5); vin((10.6,), 0, 5.0, 4.6, 11.5); abox(A, -13.0, 0.6, 11.38, 11.5, Q + 3.32, Q + 4.3, hv); [baat(x, 15.0, 5.5, 2.05, C['gelhvit']) for x in (-17.6, 17.6)]
    ut(A)

def klump(A, x0, x1, y0, y1, ze, rise, akse, w, t):
    """a house as a block with its roof"""
    abox(A, x0, x1, y0, y1, Q, Q + ze, w, ('-z',)); e, r = Q + ze, Q + ze + rise; o = 0.3
    if not rise: abox(A, x0, x1, y0, y1, e, e + 0.3, t, ('-z',)); return
    if akse == 'y': cx = (x0 + x1) / 2; k = o * rise / (cx - x0); G = [[(x0 - o, y, e - k), (cx, y, r), (x1 + o, y, e - k)] for y in (y0 - o, y1 + o)]; tri = [[(x0, y, e), (cx, y, r), (x1, y, e)] for y in (y0, y1)]; nn = [(0, -1, 0), (0, 1, 0)]
    else: cy = (y0 + y1) / 2; k = o * rise / (cy - y0); G = [[(x, y0 - o, e - k), (x, cy, r), (x, y1 + o, e - k)] for x in (x0 - o, x1 + o)]; tri = [[(x, y0, e), (x, cy, r), (x, y1, e)] for x in (x0, x1)]; nn = [(-1, 0, 0), (1, 0, 0)]
    for k in range(2): A.poly([G[0][k], G[1][k], G[1][k + 1], G[0][k + 1]], t, (0, 0, 1)); A.poly(tri[k], w, nn[k])


# ---------- what the game paints, the anchors ----------
HVIT, ROD, OKER, GRAA, GRONN = M.HVIT, M.ROD, M.OKER, M.GRAA, M.GRONN
M.SONER.update({'t': {4: ('hvitbord', 'e_hvit'), 5: ('rodbord', 'e_rod')}, 'u': {4: ('rodbord', 'e_rod')}, 's': {4: ('elementmork', 'e_mork'), 5: ('aksent', 'e_aks')}, 'n': {}})
M.BYGD.update({'t': [(0.87, 0.865, 0.82), (0.49, 0.135, 0.095)], 'u': [(0.52, 0.125, 0.085)], 's': [(0.20, 0.225, 0.245), (0.90, 0.36, 0.07)], 'n': []})
M.FARGEVALG.update({'t': [[None, None], [OKER, ROD], [(0.62, 0.69, 0.66), ROD], [(0.80, 0.72, 0.52), GRAA]], 'u': [[None], [OKER], [HVIT], [(0.30, 0.38, 0.34)]], 's': [[None, None], [(0.13, 0.23, 0.36), (0.88, 0.66, 0.12)], [(0.34, 0.36, 0.36), (0.62, 0.14, 0.11)], [(0.16, 0.29, 0.25), (0.86, 0.86, 0.82)]], 'n': []})
VL = {'t': ((-20.2, 10.55, 3.9), (9.9, 10.55, 4.1)), 'u': ((-21.5, 10.35, 4.1), (11.9, 12.55, 3.6))}.get(LOOK, ())
LP = [(-10.6, 9.9), (8.0, 9.9), (18.4, 11.0)] if BY else [(-27.0, 23.9), (-2.3, 23.9), (15.6, 23.6), (26.9, 12.5)] if LOOK != 's' else [(-24.0, 1.4), (0.0, 1.4), (24.0, 1.4), (7.4, 23.6), (26.4, 23.6)]
KAI = {'t': ('pel', 'tre'), 'u': ('pel', 'tre'), 's': ('spunt', 'asf')}

def build(fine=True):
    M.S = M.Sett(); tun_n(fine) if BY else M.kai(*KAI[LOOK], fine)
    if fine:
        M.INFO = {'t': bygg_t, 'u': bygg_u, 's': bygg_s, 'n': bygg_n}[LOOK]()
        if not BY: M.stolper(LOOK != 's', LP, ((0, 1), (1, 2), (2, 3)), 3.0, VL)
        ut(M.S.T); M.INFO['sol'] = M.S.sol; M.soner(M.S.o)
    else: enkel(); M.soner(M.S.o); return M.S.o, [box('noglass', 0, 0.01, 0, 0.01, -50, -49.99, C['ruteglass'])]
    return M.S.o, [M.S.Gl.done()]

def anchors():
    G = lambda x, y, z=Q: [round(v, 3) for v in K.to_game((x, y, z))]
    if BY:
        ax0, ax1, ay0, ay1 = APRON
        return {'apron': [ax0, ax1, ay0, ay1], 'solids': M.INFO['sol'], 'clear': [[ax0, -ay0, ax1, -ay1]], 'lamps': [G(x, y, Q + 4.95) for x, y in LP] + [G(-6.4, 10.75, Q + 2.9)], 'door': G(-6.4, 10.0), 'roller': G(10.6, 11.0), 'sign': [round(v, 3) for v in M.INFO['sign']]}
    K.HL, K.DEPTH, K.WALL_BOT = E - 0.4, B - 0.4, BOT; A = K.anchors(); [A.pop(k, None) for k in ('crane', 'truck', 'silo', 'workers', 'rounds', 'stacks', 'drop', 'door', 'pump', 'tank', 'bunker')]
    A['solids'] = [A['solids'][0]] + M.INFO['sol']; A['sign'] = [round(v, 3) for v in M.INFO['sign']]; A['lamps'] = [G(*q) for q in M.lampepos(LP, VL)]
    A['farger'] = [[None if c is None else [round(c[i] / M.BYGD[LOOK][k][i], 3) for i in range(3)] for k, c in enumerate(v)] for v in M.FARGEVALG[LOOK]]; return A

SHOTS = {'t': {'sjo': ((24.0, -36.0, 9.0), (-3.0, 10.0, 4.0), 30), 'sjo15': ((-10.0, -17.0, 3.6), (-10.0, 10.0, 5.6), 24), 'front': ((-3.0, -46.0, 5.0), (-3.0, 8.0, 5.0), 34), 'vindu': ((-9.0, 3.0, Q + 1.7), (-14.5, 10.6, Q + 2.0), 26), 'kaia': ((12.0, 2.2, Q + 1.7), (-9.0, 11.0, Q + 3.4), 24), 'ost': ((26.0, 4.0, Q + 1.8), (6.0, 14.0, Q + 2.6), 24), 'vest': ((-40.0, -16.0, 7.0), (-12.0, 12.0, 4.0), 30), 'over': ((24.0, -18.0, 30.0), (-3.0, 12.0, 0.0), 28)},
         'u': {'sjo': ((24.0, -36.0, 9.0), (-3.0, 10.0, 4.0), 30), 'sjo15': ((-6.0, -17.0, 3.6), (-9.0, 10.0, 5.6), 24), 'front': ((-3.0, -46.0, 5.0), (-3.0, 8.0, 5.0), 34), 'vindu': ((-10.0, 2.4, Q + 1.7), (-16.0, 10.4, Q + 2.2), 26), 'kaia': ((10.0, 2.6, Q + 1.7), (-6.0, 11.0, Q + 1.9), 24), 'ost': ((27.0, 3.0, Q + 1.8), (12.0, 14.0, Q + 1.8), 24), 'vest': ((-40.0, -16.0, 7.0), (-12.0, 12.0, 4.0), 30), 'over': ((24.0, -18.0, 30.0), (-3.0, 12.0, 0.0), 28)},
         's': {'sjo': ((24.0, -36.0, 9.0), (-3.0, 10.0, 4.0), 30), 'sjo15': ((-10.0, -17.0, 3.6), (-12.0, 10.0, 5.0), 24), 'front': ((-3.0, -46.0, 5.0), (-3.0, 8.0, 5.0), 34), 'vindu': ((-9.0, 2.6, Q + 1.7), (-16.0, 10.6, Q + 2.2), 26), 'kaia': ((8.0, 2.4, Q + 1.7), (-12.0, 11.0, Q + 3.0), 24), 'ost': ((26.6, 3.0, Q + 1.8), (9.0, 14.0, Q + 1.8), 24), 'vest': ((-40.0, -16.0, 7.0), (-12.0, 12.0, 4.0), 30), 'over': ((24.0, -18.0, 30.0), (-3.0, 12.0, 0.0), 28)},
         'n': {'sjo': ((22.0, -34.0, 9.0), (-2.0, 12.0, 4.5), 30), 'sjo15': ((-7.0, -15.0, 3.6), (-6.0, 11.0, 5.4), 24), 'front': ((0.0, -44.0, 5.0), (0.0, 12.0, 5.0), 34), 'vindu': ((-4.0, 3.4, Q + 1.7), (-10.0, 11.5, Q + 2.2), 26), 'ost': ((20.0, 2.0, Q + 1.8), (4.0, 13.0, Q + 2.8), 24), 'vest': ((-30.0, -8.0, 6.0), (-8.0, 14.0, 4.5), 30), 'over': ((24.0, -14.0, 28.0), (0.0, 14.0, 0.0), 28)}}[LOOK]

def main():
    se = 'se' in sys.argv; os.makedirs(OUT, exist_ok=True); reset(); farger()
    solids, glass = build(True); print('%s: %d trekanter' % (LOOK, sum(len(p.vertices) - 2 for o in solids for p in o.data.polygons)), flush=True)
    if 'tell' in sys.argv and not se: return
    join(solids, 'BOAT0'); join(glass, 'GLASS0')
    if 'fast' not in sys.argv:
        s_ = 300; bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((-s_, -s_, 0), (s_, -s_, 0), (s_, s_, 0), (-s_, s_, 0))]); extra = [obj_from_bm('water', bm, [mat('water', (0.03, 0.09, 0.12), 0.9)])]
        yb = APRON[3] if BY else B; ys = [yb - 0.4, yb + 0.35, 90, 300]; zs = [-4.0, Q - 0.03, 9.0, 25.0]; extra.append(grid('shore', [[(x, y, z) for y, z in zip(ys, zs)] for x in (-300, 300)], lambda i, j: mat('land', (0.27, 0.31, 0.22), 0.05), out=lambda c: (0, 0, 1)))
        if BY: extra += [box('r_deck', -42.0, 42.0, 0.0, 9.6, -3.0, Q, mat('r_deck', (0.52, 0.53, 0.50), 0.1)), cyl('r_tank', (0.1, 6.2, Q + 1.45), (4.7, 6.2, Q + 1.45), 1.05, mat('r_tank', (0.9, 0.91, 0.9), 0.35), 18)]
        sr = bpyutil.setup_render; bpyutil.setup_render = lambda w_, h_, samples=32, **kw: sr(w_, h_, int(os.environ.get('SAMPLES', '16')), **kw); n = [a for a in sys.argv[1:] if a in SHOTS] or list(SHOTS); beauty(OUT, 'bu_' + LOOK, 0.0, [(k, *SHOTS[k]) for k in n])
        if se: return
        for o in extra: bpy.data.objects.remove(o, do_unlink=True)
    ex = {'frame': 'kystfiske harbour %s: x along the quay face, y up from mean sea level, z out to sea; metres' % ('shop' if BY else 'unit'), 'name': L['name'], 'look': LOOK, 'anchors': anchors()}
    export_boat(build, K.to_game, K.to_game_n, OUT, FILE + '.glb', os.path.join(ROOT, 'src', 'data', FILE + '.b64'), ex, side=None, dry='dry' in sys.argv)
    if 'dry' not in sys.argv: fjern(ROOT)


if __name__ == '__main__':
    main()
