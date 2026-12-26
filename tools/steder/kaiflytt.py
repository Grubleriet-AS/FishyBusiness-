#!/usr/bin/env python3
"""The places whose berth is too shallow by the chart are moved to the nearest real quay with water enough (step 289, DY3 of
docs/planer/dybde-naer-land.md; Jonas 22.12.2026: «Flytt til ekte kai», «Vi må forholde oss til ekte dybdedata», no dredging).

The 50 m depth model and the harbours' dug basins hid it: by Kartverket's «Sjøkart – Dybdedata» the berth of most places lies on a few
decimetres of water, often some metres from a quay that has plenty. What is read (all made by tools/map/sjokart.py into DIR): the places as
the game has them (steder-*.json), 5 m cells of depth round each (sjokart/*.npz) and the real quays (sjokart/kaier.json).

For a place and a boat it takes:
  - the berth: her hull along the unit's face, where the game lays her (01-world.js UNIT and UNIT_Y berth.main, 07-harbours.js berthPose),
    with KEEL m under her at chart datum (the lowest tide);
  - the way in: water for her draught and KEEL from the window's edge to the berth with room to each side, over what is water both on the
    chart and in the game (the fine coast, fotavtrykk.land_fine);
  - a cell the chart is not sure of (it says only a wide interval there, no number near) never says a berth is too shallow: a place is not moved for it.
A place that is too shallow for one of its boats goes to the real quay within REACH m that is deep and long enough for most of them, the
coast's boats before the ocean fleet's, and the nearest of those. The rules of docs/handelssteder.md hold for the new face: SPACE km to
every other place and YARDS km to the other yards (or no nearer than before where it was less), land behind it and a way to the sea by the
game's own coast (landflytt.py), no bridge and nothing fixed in the berth (fotavtrykk.measure), no more open to the ocean than before.
A quay where a ferry or the coastal route's ship lies (src/data/ferje.json) is hers: a boat within FERRY m of her side does not lie there, and
no unit is set down where she comes in, nor where a sea mark stands in the berth.
Only the face changes: q of the plants in src/data/mottak.json, the entry in src/data/steder.json (with «was», so an old save finds its
quay: steder.py move_sted). The register's place, the postal town and the name stay. Nothing sets a depth by hand.

    python3 tools/steder/kaiflytt.py DIR [--sted id,…] [--liste FILE.json] [--jobber N]      finds the quays, into DIR/kaiflytt.json
    python3 tools/steder/kaiflytt.py DIR --skriv [--sted id,…] [--liste FILE.json]           and writes them to src/data/
"""
import argparse, functools, json, math, os, sys, time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
for p in ('steder', 'mottak', 'map', 'autonav'): sys.path.insert(0, str(ROOT / 'tools' / p))
import numpy as np
from scipy import ndimage
import fotavtrykk as F
from pack import unmed8
import mottak
from landflytt import land_gap, sea_way, cost, tot, GAPOK, WAYR, STEDER, MOTTAK, RORBU
from steder import move_sted, sted_id

_inS, _bS = F.in_senja, F.SENJA.bounds
F.in_senja = lambda x, z: _bS[0] <= x <= _bS[2] and _bS[1] <= z <= _bS[3] and _inS(x, z)   # (asked for every building round every try)
env = functools.lru_cache(12)(lambda i, j: F.Env(i * 300., j * 300., 365))   # (what stands round a try: one for the tries near each other)
HALF, CELL, N = 900, 5.0, 360          # the windows (sjokart.py)
KEEL = 0.5                             # m under the keel (17-farbar.js FARB.keel, 11-route.js LEIA.minOver)
REACH = 900.0                          # m from the old berth to the new one, at most
SPACE, YARDS = 1.5, 5.0                # km (steder.py)
LAND, SURE, LOOSE, DRY, BLANK = 0, 1, 2, 3, 4
ALONG = {False: -5.0, True: -20.0}     # the main berth's middle along the unit's face (a yard's big unit: True)
FUEL = {False: 16.5, True: 30.0}       # and the bunker berth's (the plants and the yards)
OWN = os.environ.get('KAI_EGEN') != '0'   # the place's own quay set out to the water where no real quay does (KAI_EGEN=0: never, such a place gets a limit)
STEP = 8.0                             # m between the tries along a quay
FUELM = 100.0
HAVM = 100.0
SLACK = 15.0                          # m nearer to a neighbour it already stood too near (Kjøllefjord's shop, 605 m from the plant), at most
FERRY = 5.0                            # m between a boat at her berth and a ferry at hers, at least
OPEN = 5.0                             # m: what an unsure cell may be at most here (its interval always reaches 5 m, sjokart.py sure)
LEVELS = np.round(np.arange(0, 8.61, 0.1), 1)
INN = ROOT / 'src' / 'data' / 'innseiling.json'
# faces with no way to, as x, z and how far round it. By Autonav's planner with the chart's depths (grenser.py --dybde): Vannvåg yard's nearest
# free quay is inside a mole with no opening in the coast line, Florø yard's in a small basin with a boat moored in its mouth, Trondheim yard's
# and Kjøllefjord shop's too narrow for her to turn in. By the Autonav the players have until 2.0 is out, for the 21 m boat (benk.py --autonav
# gammel): Mandal's shop up the river, Farsund's yard inside the bridge, Melandsjø's behind its shoals. And Seløy's plant only so that it goes
# 4 m farther along the same quay, where the game measures room enough under the 21 m boat
NOWAY = {'sv939598_268150': (939548.7, 268257.5, 120), 'sv222369_1179688': (222358.4, 1179689.8, 45), 'sv520573_1007674': (520556.6, 1007277.0, 60), 'sb1197292_132829': (1197250.7, 132845.3, 45),
         'sb309606_1596130': (310032.0, 1595922.0, 60), 'sv267275_1582086': (266876.0, 1582375.0, 80), 'sv443667_978429': (443745.1, 978373.7, 40),
         'mN1098': (625096.1, 724437.0, 6)}
HAV = ('ringnot38', 'autoliner', 'snokrabbe', 'bunntral', 'pelagisk')


def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))


def places(d):
    P = {}
    for f in sorted(Path(d).glob('steder*.json')): P.update(read(f))
    if not P: sys.exit('no places: python3 tools/map/sjokart.py steder DIR first')
    for q in P.values(): q['e'], q['n'] = round((q['x'] - 250000) / CELL) * CELL, round((8050000 - q['z']) / CELL) * CELL
    return P


class Win:
    """The water round a place: the chart's cells over the game's own coast, and what depth reaches each cell from the window's edge."""
    def __init__(s, d, k, q, unit):
        z = np.load(Path(d) / 'sjokart' / (k + '.npz')); s.Z = np.where(z['z'] == -32768, np.nan, z['z'] / 10.); s.K = z['k']; s.e, s.n = q['e'], q['n']; s.x0, s.z0 = s.e - HALF + 250000, 8050000 - s.n - HALF
        f = Path(d) / 'kyst' / (k + '.npy')   # (the game's coast over the window: the slow part, kept in DIR)
        if f.exists(): G = np.load(f)
        else: c = (np.arange(N) + .5) * CELL; G = np.array([[F.land_fine(s.x0 + x, s.z0 + y) for x in c] for y in c]); f.parent.mkdir(exist_ok=True); np.save(f, G)
        s.G = G
        if unit is not None: G = G & ~s.inside(unit)   # (the place's own basin is water in the game, whatever the coast says: 01-world.js inHarbourPocket)
        s.Zo = np.where((s.K == LOOSE) | (s.K == BLANK), np.fmax(s.Z, OPEN), s.Z); s.sea, s.opt, s.memo = np.where(G, np.nan, s.Z), np.where(G, np.nan, s.Zo), {}
    def inside(s, u):
        g = u.g; X, Y = np.meshgrid(s.x0 + (np.arange(N) + .5) * CELL, s.z0 + (np.arange(N) + .5) * CELL); dx, dz = X - u.o[0], Y - u.o[1]
        lx, lz = dx * u.u[0] + dz * u.u[1], dx * u.n[0] + dz * u.n[1]; return (np.abs(lx) <= g['basinX']) & (lz > 0) & (lz <= g['basinZ'])
    def way(s, kind, room):
        """The shallowest depth on the best way to each cell, by steps of 0.1 m, with room (m) to each side."""
        if (kind, room) not in s.memo:
            r = int(round(room / CELL)); W = np.where(np.isnan(getattr(s, kind)), -99., getattr(s, kind)); W = ndimage.grey_erosion(W, footprint=np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r + .1)
            B = np.full(W.shape, -9.); edge = np.zeros(W.shape, bool); edge[[0, -1]] = True; edge[:, [0, -1]] = True
            for v in LEVELS:
                lab, m = ndimage.label(W >= v, structure=np.ones((3, 3)))
                if not m: break
                on = np.zeros(m + 1, bool); on[np.unique(lab[edge])] = True; on[0] = False; B[on[lab]] = v
            s.memo[(kind, room)] = B
        return s.memo[(kind, room)]
    def at(s, A, x, z, off):
        j, i = np.floor((np.asarray(x) - s.x0) / CELL).astype(int), np.floor((np.asarray(z) - s.z0) / CELL).astype(int); ok = (i >= 0) & (j >= 0) & (i < N) & (j < N); out = np.full(np.shape(x), off); out[ok] = A[i[ok], j[ok]]; return out


_pts = {}
def outline(B, c):
    """The points asked for each boat of B at a berth whose middle is c m along the unit's face: under her hull along it, and just off it, where her way in ends."""
    key = (tuple((t, b['L'], b['B']) for t, b in B.items()), c)
    if key not in _pts:
        H, V, h, v = [], [], [0], [0]
        for b in B.values():
            H.append(np.array([(c + f, a) for a in np.linspace(.4, .4 + b['B'], 3) for f in np.arange(-b['L'] / 2 + 1, b['L'] / 2 - .99, 2.)])); h.append(h[-1] + len(H[-1]))
            V.append(np.array([(c + f, a) for a in np.arange(b['B'] / 2, 27, 4.) for f in np.arange(-12, 13, 4.)])); v.append(v[-1] + len(V[-1]))
        _pts[key] = (np.concatenate(H).T, h[:-1], np.diff(h), np.concatenate(V).T, v[:-1], np.diff(v), np.array([t in HAV for t in B]))
    return _pts[key]


def fits(w, u, B, kind='sea', c=None):
    """{boat: (the least water under her at the unit's berth, the shallowest on her way in)}, by the chart ('sea') or giving an unsure cell its best ('opt')."""
    if not B: return {}
    H, h, nh, V, v, nv, hav = outline(B, ALONG[u.y] if c is None else c); to = lambda P: (u.o[0] + u.u[0] * P[0] + u.n[0] * P[1], u.o[1] + u.u[1] * P[0] + u.n[1] * P[1])
    # (as the game reads it: her own pocket is water, and a cell the chart has as land there is dry)
    z = w.at(w.Z if kind == 'sea' else w.Zo, *to(H), np.nan); dry = np.isnan(z); ved = np.minimum.reduceat(np.where(dry, 99., z), h); ved = np.where(np.add.reduceat(dry, h) > .4 * nh, -9., ved)
    x, y = to(V); way = np.maximum.reduceat(np.where(np.repeat(hav, nv), w.at(w.way(kind, 10.), x, y, -9.) if hav.any() else -9., w.at(w.way(kind, 5.), x, y, -9.)), v)
    return {t: (float(a), float(b)) for t, a, b in zip(B, ved, way)}


def good_for(w, u, B, L=1e9, kind='sea', c=None):
    """The boats of B that lie and get in at the unit's face, on a quay L m long."""
    fe = ferries(*u.w(ALONG[u.y] if c is None else c, 5.))
    return [t for t, v in fits(w, u, B, kind, c).items() if free(u, B[t], ALONG[u.y] if c is None else c, fe) and (B[t]['L'] + 2 <= .9 * L if t in HAV and not u.y else B[t]['L'] <= L) and min(v) >= B[t]['T'] + KEEL - 1e-6]   # (an ocean vessel at a plant: the game's quay rule, portWhy)


_ferry = None
def ferries(x, z, r=160.):
    """The ferries' and the coastal route's places at their quays near x, z (m), as boxes [corner, …] (05b-ferje.js ferjeAt: half her length off the end of her leg, bow in)."""
    global _ferry
    if _ferry is None:
        D = read(ROOT / 'src' / 'data' / 'ferje.json'); legs = {}; C = {}
        SIZE = [[(34., 9.6), (64., 13.4), (112., 17.5)], [(27., 8.6), (35., 10.5)], [(19.9, 6.5), (28., 8.)]]   # (05b-ferje.js FERJE_SIZE and KYST_SIZE)
        for a, b, f in D['l']: v = np.cumsum(np.array(f, float).reshape(-1, 2), 0); legs[a, b] = v; legs[b, a] = v[::-1]
        for q, (L, B) in [(p[0], SIZE[s.get('y') or 0][s['k']]) for s in D['s'] for p in s['p']] + [(D['k']['p'], (136., 21.5))]:
            for a, b in zip(q, q[1:]):
                for v in (legs[a, b], legs[a, b][::-1]):
                    d = np.hypot(*np.diff(v, axis=0).T); c = np.r_[0, np.cumsum(d)]; o = min(L / 2 + 8, c[-1] / 4); k = min(int(np.searchsorted(c, o, 'right')) - 1, len(d) - 1); e = (v[k + 1] - v[k]) / d[k]; m = v[k] + e * (o - c[k])
                    C[tuple(np.round(m)), L] = (m, box(m, e, L, B))
        _ferry = np.array([m for m, _ in C.values()]), [b for _, b in C.values()]
    return [_ferry[1][i] for i in np.flatnonzero(np.hypot(_ferry[0][:, 0] - x, _ferry[0][:, 1] - z) < r)]


@functools.lru_cache(64)
def marks(tx, tz):
    """The sea marks and the lights of one tile of the game's packs (01e-marks.js), as points (m)."""
    p = F.PK.get(('chart', tx, tz)); out = []
    if p:
        b, idx = F.pack(p)
        for k, e in idx.items():
            if k.startswith('marks:') and tuple(int(v) // F.B for v in k.split(':')[1:]) == (tx, tz): j = json.loads(F.inflate(b[e[0]:e[0] + e[1]])); out += [(q[0] * 1000, q[1] * 1000) for q in j['marks'] + j['lights']]
    return out


def mark_in(u):
    """Whether a sea mark stands where the boats lie along the unit's face or go straight off it."""
    x, z = u.w(0, 10); T = F.TILE * 1000; e = u.g['E']
    return any(abs(a) < e + 2 and -2 < b < (24 if u.y else 14) for i in (-1, 0, 1) for j in (-1, 0, 1) for m in marks(int(x // T) + i, int(z // T) + j) if abs(m[0] - x) < 200 and abs(m[1] - z) < 200 for a, b in (u.L(*m),))


def box(m, e, L, B): e = np.asarray(e); s = np.array([-e[1], e[0]]); return np.array([m + e * L / 2 * i + s * B / 2 * j for i, j in ((1, 1), (1, -1), (-1, -1), (-1, 1))])
def gap(P, Q):
    """m between two boxes over the best axis (under 0 where they overlap)."""
    return max(max((P @ n).min() - (Q @ n).max(), (Q @ n).min() - (P @ n).max()) for e in (P[1] - P[0], P[2] - P[1], Q[1] - Q[0], Q[2] - Q[1]) for n in (e / np.hypot(*e),))
def free(u, b, c, near): m = np.array(u.w(c, .4 + b['B'] / 2)); return all(gap(box(m, u.u, b['L'], b['B']), f) >= FERRY for f in near)


def rank(ts): h = sum(t in HAV for t in ts); return (len(ts) - h, h)


_expo = {}
def expo(x, z):
    """How open to the ocean it is at x, z (m), 0-1: the game's own layer (01-world.js exposure reads it)."""
    if z < 0: return 0.   # (Svalbard: off the layer)
    L = F.PK[('core', 0, 0)]; ix, iy = int(x // 500), int(z // 500); k = (ix // 100, iy // 100)
    if k not in _expo: b, idx = F.pack(L); e = idx['expo:%d:%d' % k]; _expo[k] = unmed8(F.inflate(b[e[0]:e[0] + e[1]]), 100)
    return float(_expo[k][iy % 100, ix % 100]) / 255


def allowed(k, kind, old, new, at):
    """Why the rules of docs/handelssteder.md say no to a place at new (m), None where they do not. at: {id: (x, z, kind)} of every place as it stands now."""
    for i, (x, z, w) in at.items():
        if i == k: continue
        d = math.hypot(new[0] - x, new[1] - z)
        if d < SPACE * 1000 and d < math.hypot(old[0] - x, old[1] - z) - SLACK: return 'nearer than %.1f km to %s' % (SPACE, i)
    if kind == 'verft':
        yd = lambda p: min([math.hypot(p[0] - x, p[1] - z) for i, (x, z, w) in at.items() if w == 'verft' and i != k] + [1e9])
        if yd(new) < min(YARDS * 1000, yd(old)) - 1000: return 'nearer than %g km to another yard' % YARDS
    return None


def ground(a):
    """What the game's own land, bridges, piers and houses say of a unit at a face: (why not or None, how much stands in its way)."""
    kind, x, z, an = a; u = F.make_unit('x', kind, x / 1000, z / 1000, an)
    e, b = u.g['E'], u.g['B']; rect = lambda a0, a1, b0, b1: np.array([u.w(*c) for c in ((a1, b0), (a1, b1), (a0, b1), (a0, b0))])   # (its deck and buildings, and the bunker berth)
    if any(gap(P, f) < g for f in ferries(x, z) for P, g in ((rect(-e, e, -b, 0), 0), (rect(FUEL[u.y] - 8, FUEL[u.y] + 8, .4, 5), 2))): return 'a ferry lies there', 0
    if mark_in(u): return 'a sea mark', 0
    try:
        if land_gap(u) > GAPOK: return 'off the land', 0
        if sea_way(u) < WAYR: return 'no way to the sea by the coast', 0
        m = F.measure(u, env(round(x / 300), round(z / 300)))
        # (the piers, slabs and breakwaters that reach onto the unit or into its basin go in the game, 11b-obstacles.js vecDrawn; a bridge does not)
        if m.get('bru'): return 'a bridge', 0
    except F.Missing: return 'no map', 0
    return None, round(cost(m) + tot(m, 'molo_note'), 1)


def units(hav=()):
    """The places that can move: their unit, where it is written (('m', the register's id) or ('s', its number in steder.json)), and every place's point."""
    P, _ = F.load_places(); M, S, RB = read(MOTTAK), read(STEDER), read(RORBU)['r']; hx, hy = F.LG(59.028, 26.698)
    pts = [(x['q'][0], x['q'][1], ('m', x['id'])) for x in M['m'] if x.get('q')] + [(r[0], r[1], ('s', i)) for i, r in enumerate(S['r'])]
    pts += [(r[0], r[1], ('r', i)) for i, r in enumerate(RB)] + [(56.058, 53.575, ('f', 0)), (float(hx), float(hy), ('n', 0))]
    # (the ocean fleet's own plants, 06b-coastports.js havOnly, which fotavtrykk.py leaves out)
    have = {u.ref for u in P if hasattr(u, 'ref')}
    for x in M['m']:
        if x['id'] in hav and ('m', x['id']) not in have: u = F.make_unit('m' + x['id'], 'mottak', *x['q'][:3]); u.ref = ('m', x['id']); P.append(u)
    return [u for u in P if hasattr(u, 'ref')], [u for u in P if not hasattr(u, 'ref')], pts, M, S


_osm = None
def near_osm(c):
    """OpenStreetMap's quays and piers mapped as areas (the packs' faces of kind 0 and 2) near c, as the chart's: [x, z, a, length, -, a depth not known here, -]."""
    global _osm
    if _osm is None: X, Y, A, Ln, D, K = mottak.quay_faces(F.GAME); w = (Ln >= 8) & np.isin(K, (0, 2)); _osm = np.stack([X[w] * 1000, Y[w] * 1000, A[w], Ln[w]], 1)
    return [(*v, 0, 99, 0) for v in _osm[np.hypot(_osm[:, 0] - c[0], _osm[:, 1] - c[1]) < REACH + 80].tolist()]


def look(a):
    """One place: which of its boats the chart lets lie there now, and the faces on real quays that take more of them, the best first."""
    d, k, q, ref, unit, Q, pts = a; kind, x, y, an0 = unit; an = an0; u = F.make_unit(k, kind, x, y, an); w = Win(d, k, q, u); B = q['bater']
    now, may, f = good_for(w, u, B), good_for(w, u, B, kind='opt'), fits(w, u, B); r = {'id': k, 'ref': ref, 'navn': q['navn'], 'slag': q['slag'], 'lat': q['lat'], 'tar': list(B), 'naa': now, 'kanskje': [t for t in may if t not in now], 'bater': {t: [round(v, 1) for v in f[t]] for t in ('skiff', 'sjark', 'kyst21') if t in B}}
    r['nei'] = {}
    if set(may) | set(now) >= set(B): return r, []
    c0 = np.array(u.w(ALONG[u.y], 2.)); out = []; have = rank(set(now) | set(may))
    # the real quays: the chart's, and OpenStreetMap's (the quays and the piers mapped as areas in the game's packs); and last the place's own
    # quay with its front set out to where there is water, for a place no real quay does for
    own = [(u.o[0] + u.u[0] * (ALONG[u.y] + s) + u.n[0] * o, u.o[1] + u.u[1] * (ALONG[u.y] + s) + u.n[1] * o, an + r, 1e9, 0, 99, 1, 'egen') for r in (0, -.2, .2) for s in np.arange(-24, 25, 8) for o in np.arange(0, 21, 2)] if OWN else []
    for x, z, an, l, lo, mid, sure, src in [(*v, 'kart') for v in Q] + [(*v, 'osm') for v in near_osm(c0)] + own:
        if math.hypot(x - c0[0], z - c0[1]) > REACH + l / 2 and src != 'egen' or mid < min(b['T'] for b in B.values()) + KEEL: continue
        nx, nz = math.cos(an), math.sin(an); m = max(0., l / 2 - 5) if src != 'egen' else 0.
        for s in np.unique(np.r_[0, np.arange(-m, m + .1, STEP)]):
            for o in (0., 2., 4.) if src != 'egen' else (0.,):
                # (the berth's middle s m along the quay; the unit's u is [nz, -nx], its middle ALONG m from the berth's)
                bx, bz = x + nz * s + nx * o, z - nx * s + nz * o; dist = math.hypot(bx - c0[0], bz - c0[1])
                if dist > REACH or k in NOWAY and math.hypot(bx - NOWAY[k][0], bz - NOWAY[k][1]) < NOWAY[k][2]: continue
                v = F.make_unit(k, kind, (bx - nz * ALONG[u.y]) / 1000, (bz + nx * ALONG[u.y]) / 1000, an); g = good_for(w, v, B, l)
                if rank(g) > have and (src != 'egen' or rank(g)[0] > have[0]):   # (its own quay is not set out for the ocean fleet's sake)
                    # (of two as good for the boats: the nearer, a quay whose bunker berth she cannot lie at counted as FUELM m farther off, one 2 m out in front of the line as 10)
                    dry = 0 if kind == 'butikk' else 1 - len(good_for(w, v, {t: B[t] for t in g if t not in HAV}, c=FUEL[u.y])) / max(1, sum(t not in HAV for t in g))
                    out.append((rank(g), round(dist + 5 * o + FUELM * dry + 15 * (src == 'osm'), 1), [round(v.o[0], 1), round(v.o[1], 1)], round(an % (2 * math.pi), 3), l if l < 1e9 else None, src, g, round(dist)))
    # (the place's own quay set out only where it does for more of the coast's boats than any real one)
    # (the coast's boats decide; an ocean vessel more is worth HAVM metres: she took Husøy's plant 170 m, out of its inner harbour)
    key = lambda c: (-c[0][0], c[5] == 'egen', c[1] - HAVM * c[0][1]); out.sort(key=key); keep = []; n = Counter(); no = Counter(); o0 = (u.o[0], u.o[1]); e0 = expo(*c0)
    for c in out:
        if len(keep) >= 6 or n[(c[0], c[5] == 'egen')] >= 40: continue
        why = allowed(k, kind, o0, c[2], pts) or ('more open to the ocean' if expo(*c[2]) > max(e0 + .1, .35) else None); n[(c[0], c[5] == 'egen')] += not why
        if not why: why, g = ground((kind, c[2][0], c[2][1], c[3]))
        if why: no[why.split(' to ')[0]] += 1
        else: v = F.make_unit(k, kind, c[2][0] / 1000, c[2][1] / 1000, c[3]); keep.append([c[0], round(c[1] + 2 * g, 1), *c[2:], g, max([round(min(f[0] for f in fits(w, v, {t: B[t] for t in c[6]}).values()), 1)] + [math.ceil((B[t]['T'] + KEEL) * 10 - 1e-6) / 10 for t in c[6] if t in HAV])])   # (the least under any of them, and at least what the ocean vessels it takes need, 06b-coastports.js: their berths reach farther out than the skiff's by the wall)
    r['nei'] = dict(no.most_common(3)); r['hinder0'] = ground((kind, *o0, an0))[1]; return r, sorted(keep, key=key)


def write(J, only):
    moved = J['flyttet']
    """The moves into src/data/mottak.json (q) and src/data/steder.json (the entry, with «was» for the saves). A quay whose length is not known, the place's own, keeps the length it had."""
    M, S = read(MOTTAK), read(STEDER); n = Counter()
    # (to the decimetre, never on the half metre: a shop's id is its metres rounded, and Python and the game round a half each its own way)
    km = lambda v: (lambda d: (d + (d % 10 == 5)) / 10000)(round(v * 10))
    for r in moved:
        if only and r['id'] not in only and r['navn'] not in only: continue
        what = r['ref'][0] if r['ref'] else 'senja'; new = lambda old: [km(r['til'][0]), km(r['til'][1]), r['retning'], round(r['lengde'] or old[3], 1), r['dybde']]
        if what == 'senja': S.setdefault('senja', {})[r['id']] = new([0, 0, 0, 54.8])   # (Senja's own plants, set in 01-world.js UNITS: moved by 06c-steder.js)
        elif what == 'm': x = next(e for e in M['m'] if 'm' + e['id'] == r['id']); q = new(x['q']); x['q'] = q + [x['q'][5], round(math.hypot(q[0] - x['p'][0], q[1] - x['p'][1]) * 1000)]
        else: i = next(i for i, e in enumerate(S['r']) if sted_id(e, S) == r['id']); move_sted(S, i, new(S['r'][i]))   # (by the id the saves have, so the order of the file and an earlier move do not matter)
        n[what] += 1
    S['r'].sort(key=lambda o: (o[0], o[1]))
    if not only: M['meta']['kaiflytt'] = '%d plants moved to a quay with the water their boats need by Kartverket\'s chart, tools/steder/kaiflytt.py' % n['m']; S['meta']['kaiflytt'] = '%d shops and yards%s moved to a quay with the water their boats need by Kartverket\'s chart, tools/steder/kaiflytt.py' % (n['s'], ' and %d of Senja\'s own plants' % n['senja'] if n['senja'] else '')
    for f, d in ((MOTTAK, M), (STEDER, S)): json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    # the places that stay because the chart is not sure there (Jonas 22.12.2026: a place is not moved because an unsure cell is shallow): sjokart.py lag
    # gives those cells what the chart's own interval has room for
    I = read(INN); I['usikre'] = sorted(r['id'] for r in J['staar'] if r['kanskje']); INN.write_text(json.dumps(I, ensure_ascii=False, indent=1), encoding='utf-8')
    print('skrev', dict(n), 'usikre', len(I['usikre']))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('dir', type=Path); ap.add_argument('--skriv', action='store_true', help='write the moves of DIR/kaiflytt.json (or --liste), of --sted only when given'); ap.add_argument('--sted'); ap.add_argument('--liste', type=Path); ap.add_argument('--jobber', type=int, default=os.cpu_count()); a = ap.parse_args()
    if a.skriv: return write(read(a.liste or a.dir / 'kaiflytt.json'), set((a.sted or '').split(',')) - {''})
    P = places(a.dir); U, L, far, M, S = units({k[1:] for k, q in P.items() if q['slag'] == 'havmottak'}); Q = np.array(read(a.dir / 'sjokart' / 'kaier.json')['kaier']); jobs = []; no = []; kind = {}
    for k, q in P.items():
        u = min(U + L, key=lambda u: math.hypot(u.o[0] + u.n[0] * 15 - q['px'], u.o[1] + u.n[1] * 15 - q['pz'])); kind[k] = u if math.hypot(u.o[0] + u.n[0] * 15 - q['px'], u.o[1] + u.n[1] * 15 - q['pz']) < (2 if hasattr(u, 'ref') else 25) else None   # (Senja's own have their harbour point set by hand)
    # every place as it stands: the game's own, the rorbuer, Father's naust and Finnsnes (the register's other buyers are no places of their own)
    at = {k: (kind[k].o[0], kind[k].o[1], kind[k].kind) if kind[k] else (q['px'], q['pz'], 'havn') for k, q in P.items()}; at.update({'%s%s' % r: (x * 1000, y * 1000, r[0]) for x, y, r in far if r[0] in 'rfn'})
    for k, q in P.items():
        u = kind[k]
        if a.sted and k not in a.sted.split(',') and q['navn'] not in a.sted.split(','): continue
        if not u or not q['bater'] or not (a.dir / 'sjokart' / (k + '.npz')).exists(): no.append((q['navn'], 'no unit' if not u else 'no boats' if not q['bater'] else 'no chart')); continue
        near = Q[np.hypot(Q[:, 0] - u.o[0], Q[:, 1] - u.o[1]) < REACH + 250]; jobs.append((a.dir, k, q, getattr(u, 'ref', None), (u.kind, u.o[0] / 1000, u.o[1] / 1000, math.atan2(u.n[1], u.n[0])), near.tolist(), {i: v for i, v in at.items() if math.hypot(v[0] - u.o[0], v[1] - u.o[1]) < 7000}))
    print(len(jobs), 'places;', len(no), 'left out:', no[:14], flush=True)
    jobs.sort(key=lambda j: (j[4][2] // 60, j[4][1] // 60))   # (neighbours to the same worker, which has read the map there)
    t0 = time.time(); moved, stay = {}, {}; worth = lambda c: (c[0][0], c[5] != 'egen', HAVM * c[0][1] - c[1]); full = lambda r, c: c is not None and len(c[6]) == len(r['tar'])
    with ProcessPoolExecutor(a.jobber) as ex:
        for turn in range(3):
            # one after the other, the shortest move first, so two places never go to the same quay; then again those the others stood in the way of
            for j in jobs: j[-1].update({i: at[i] for i in j[-1]})
            R = [v for v in ex.map(look, jobs, chunksize=4)]; again = set(); was = dict(at)
            for r, C in sorted(R, key=lambda v: (v[1][0][1] if v[1] else 0, v[0]['id'])):
                i = r['id']; u = kind[i]; c = next((c for c in C if not allowed(i, u.kind, u.o, c[2], at)), None)
                if c and (i not in moved or worth(c) > worth(moved[i][1])): at[i] = (*c[2], u.kind); moved[i] = (r, c); stay.pop(i, None)
                elif i not in moved: stay[i] = r
                if any('nearer' in w for w in r['nei']) or (C and c is not C[0]) and not full(r, moved.get(i, (0, None))[1]): again.add(i)
            again = {i for i in again if any(at[n] != was[n] and math.hypot(at[n][0] - at[i][0], at[n][1] - at[i][1]) < 3300 for n in at)}
            print('turn', turn + 1, round(time.time() - t0), 's', len(moved), 'moved', len(stay), 'stay', len(again), 'to be asked again', flush=True); jobs = [j for j in jobs if j[1] in again]
            if not jobs: break
    moved, stay = list(moved.values()), list(stay.values())
    out = a.liste or a.dir / 'kaiflytt.json'
    out.write_text(json.dumps({'flyttet': [{**r, 'fra': [round(kind[r['id']].o[0], 1), round(kind[r['id']].o[1], 1)], 'til': c[2], 'retning': c[3], 'lengde': c[4], 'kilde': c[5], 'tar_naa': c[6], 'm': c[7], 'hinder': c[8], 'dybde': c[9]} for r, c in moved], 'staar': stay, 'utenfor': no}, ensure_ascii=False, indent=0), encoding='utf-8')
    print(len(moved), 'moved,', len(stay), 'stay, of them', sum(set(r['naa']) | set(r['kanskje']) >= set(r['tar']) for r in stay), 'deep enough for all their boats or not known to be too shallow')


if __name__ == '__main__': main()
