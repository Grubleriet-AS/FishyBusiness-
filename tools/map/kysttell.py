# Every tile of a coast counted against its source, type by type (VK5 del b, step 348, docs/planer/verden.md). The counter reads the
# archive (ovarkiv.py) and the finished packs (out/national-<coast>/game, what the release holds) with readers of its own, so neither a fault
# in the builders nor something that never came into the packs hides itself.
#   python3 tools/map/kysttell.py <coast> [tx,ty ...] [--merker <dir>] [--ut fil.json]   a line per tile; exit 1 when a tile lacks
#                                                                       something. <dir> holds the source of the release
#                                                                       'sjomerker' of kyster.json: without it the marks are not counted
#   python3 tools/map/kysttell.py prove                                 the readers' and the limits' own checks, without network
# What is counted as the builders' rules have it: buildings with their middle in the tile and at most 2 km from its sea, the piers, the
# breakwaters and the quays by their middle, the road (km, without bridges and tunnels), that every bridge has one, the fresh water (lines of 20 m, areas of 400 m2
# and the falls), the names with their spelling, the lights, buoys, beacons and rocks, and then the layers: the packs' the same as the tile's, water under every cell of sea, the surveyed depths as they came
# from ukflis.py, the satellite colour and the trees on the land, and how much of the land has laser heights.
import os, sys, re, json, zlib, collections
import numpy as np
import frame
HER = os.path.dirname(os.path.abspath(__file__)); K = 50000.0
VEI = {'motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street', 'service', 'track', 'unknown'}
STILLE = {('lake', 'lake'), ('lake', 'oxbow'), ('lake', 'lagoon'), ('pond', 'pond'), ('reservoir', 'reservoir'), ('reservoir', 'basin'), ('water', 'water')}
SJONAVN = {'fjord', 'sea', 'ocean', 'strait', 'sound', 'bay', 'cove', 'channel'}

# ---- the built side: the finished packs (KMP1, the head's length, the head, and blocks deflated one by one), then varints, and zigzag steps
# from point to point
def pakkene(G):   # {tile: {kind: file}}
    P = {}
    for p in json.load(open(os.path.join(G, 'manifest.json')))['packs']: P.setdefault(tuple(p['tile']), {})[p['kind']] = os.path.join(G, p['file'])
    return P
def innhold(f, lag=None):   # {(entry, bx, by): its bytes}, or of the entries <lag> alone
    b = open(f, 'rb').read(); n = int.from_bytes(b[4:8], 'little'); h = json.loads(b[8:8 + n]); assert b[:4] == b'KMP1', f
    return {(q[0], q[1], q[2]): zlib.decompress(b[8 + n + q[3]:8 + n + q[3] + q[4]], -15) for q in h['blocks'] if not lag or q[0] in lag}
def post(t, f, lag): B = innhold(f, lag); return {n: B.get((n, t[0] * 5, t[1] * 5), b'') for n in lag}   # the tile's own entries lie at its first block
class Byt:
    def __init__(s, b): s.b, s.p = b, 0
    def u(s):
        v = k = 0
        while True:
            q = s.b[s.p]; s.p += 1; v |= (q & 127) << k; k += 7
            if q < 128: return v
    def z(s): v = s.u(); return (v >> 1) ^ -(v & 1)
    def punkter(s, n):
        x = y = 0; P = []
        for _ in range(n): x += s.z(); y += s.z(); P.append((x, y))
        return np.array(P, float).reshape(-1, 2)
def navnene(b):   # [(kind, name)]
    s = Byt(b); ut = []
    for _ in range(s.u() if b else 0): s.u(); s.u(); k = s.b[s.p]; s.p += 3; n = s.u(); ut.append((k, s.b[s.p:s.p + n].decode())); s.p += n
    return ut
def merker(b): return [m[:2] for v in json.loads(b or b'{}').values() for m in v]   # [(x, y)], km
def linjer(b):
    s = Byt(b); return [(s.u(), s.punkter(s.u())) for _ in range(s.u())] if b else []
def bygget(z, navn):
    b = z.get; L = lambda P: float(np.hypot(*np.diff(P, axis=0).T).sum()) / 1000 if len(P) > 1 else 0.
    kai = collections.Counter(c for c, _ in linjer(b('pier'))); w = Byt(b('water')) if z['water'] else None
    a = [w.u(), w.u(), w.u()] if w else [0, 0, 0]; broer = json.loads(b('bridge') or b'[]')
    return {'bygg': len(b('bld')) // 8, 'brygger': kai[0], 'moloer': kai[1], 'kaier': kai[2], 'vei km': sum(L(P) for _, P in linjer(b('road'))), 'bro km': sum(q[1] for q in broer) / 1000, 'vann': a[0], 'elver': a[1], 'fosser': a[2], 'navn': sorted(navn)}

# ---- the source's side, straight from the archive's files
def les(d, typ, boks, kol):
    import pyarrow.parquet as pq; from shapely import from_wkb
    f = os.path.join(d, typ.replace('/', '-') + '.parquet')
    if not os.path.exists(f): return np.zeros(0, object), {k: [] for k in kol}
    t = pq.read_table(f, columns=['geometry', *kol], filters=[('_x1', '>=', boks[0]), ('_x0', '<=', boks[2]), ('_y1', '>=', boks[1]), ('_y0', '<=', boks[3])])
    g = from_wkb(t.column('geometry').to_numpy(zero_copy_only=False)); return g, {k: t.column(k).to_pylist() for k in kol}
def kilden(d, t, mask, sprak):
    import shapely, shapely.ops; from shapely.geometry import box; from scipy import ndimage
    ox, oy = t[0] * K, t[1] * K; lo, la = frame.to_ll(*np.meshgrid(np.linspace(-.6, 50.6, 9) + ox / 1000, np.linspace(-.6, 50.6, 9) + oy / 1000)); boks = lo.min() - .02, la.min() - .01, lo.max() + .02, la.max() + .01
    def rute(g): return shapely.transform(g, lambda p: np.c_[tuple(v * 1000 - o for v, o in zip(frame.to_nat(p[:, 0], p[:, 1]), (ox, oy)))])
    inne = lambda p: (shapely.get_x(p) >= 0) & (shapely.get_x(p) < K) & (shapely.get_y(p) >= 0) & (shapely.get_y(p) < K)
    def deler(g, i): u, j = shapely.get_parts(g, return_index=True); return u, np.asarray(i)[j]
    ut = {}; flate = lambda g: np.isin(shapely.get_type_id(g), (3, 6)); linje = lambda g: shapely.get_type_id(g) == 1
    g, k = les(d, 'buildings/building', boks, []); g = rute(g[flate(g)]) if len(g) else g; c = shapely.centroid(g) if len(g) else g; c = c[inne(c)] if len(g) else c
    sjo = ndimage.distance_transform_edt(mask > 0) * 25; ut['bygg alle'] = len(c); ut['bygg'] = int((sjo[(shapely.get_y(c) // 25).astype(int), (shapely.get_x(c) // 25).astype(int)] <= 2000).sum()) if len(c) else 0
    g, k = les(d, 'base/infrastructure', boks, ['subtype', 'class']); i = np.array([0 if s == 'pier' else 1 if c == 'breakwater' else 2 if s == 'quay' else -1 for s, c in zip(k['subtype'], k['class'])], int)
    n = collections.Counter()
    if (i >= 0).any(): u, i = deler(rute(g[i >= 0]), i[i >= 0]); m = (linje(u) | flate(u)) & inne(shapely.centroid(u)); n.update(i[m].tolist())
    ut['brygger'], ut['moloer'], ut['kaier'] = n[0], n[1], n[2]
    g, k = les(d, 'transportation/segment', boks, ['subtype', 'class', 'road_flags']); m = np.array([s == 'road' and c in VEI for s, c in zip(k['subtype'], k['class'])], bool); rb = box(-500, -500, K + 500, K + 500); km = 0.; av = {'is_bridge': 0., 'is_tunnel': 0.}; BR = []
    if m.any():
        r = rute(g[m]); km = float(shapely.length(shapely.intersection(r, rb)).sum()) / 1000
        for q, fl in zip(r, [f for f, v in zip(k['road_flags'], m) if v]):
            e = 0; X = []   # the stretches that are a bridge or a tunnel, joined (a bridge is often flagged for each of its decks)
            for f in fl or []:
                hva = next((v for v in ('is_bridge', 'is_tunnel') if v in (f.get('values') or [])), None); a, b = f.get('between') or (0, 1)
                if hva: X.append((a or 0, 1 if b is None else b, hva))
            for a, b, hva in sorted(X):
                a = max(a, e)
                if b <= a: continue
                p = shapely.intersection(shapely.ops.substring(q, a, b, normalized=True), rb); av[hva] += float(p.length) / 1000; e = b
                if hva == 'is_bridge' and p.length: BR.append(shapely.intersection(p, box(0, 0, K, K)))
    ut['vei km'] = km - sum(av.values()); ut['bro km'] = av['is_bridge']; ut['tunnel km'] = av['is_tunnel']; ut['broer'] = [p for p in BR if p.length]
    g, k = les(d, 'base/water', boks, ['subtype', 'class', 'is_salt', 'names']); s, c = np.array(k['subtype'], object), np.array(k['class'], object); fersk = np.array([not v for v in k['is_salt']], bool)
    ut['elver'] = ut['vann'] = ut['fosser'] = ut['sjoens vann'] = 0
    if len(g):
        m = fersk & np.isin(s, ('stream', 'river', 'canal')) & np.isin(shapely.get_type_id(g), (1, 5)); u, _ = deler(shapely.simplify(rute(g[m]), 4), np.zeros(m.sum())); u = u[shapely.length(u) >= 20]; ut['elver'] = int(inne(shapely.line_interpolate_point(u, .5, normalized=True)).sum()) if len(u) else 0
        m = fersk & flate(g) & np.array([(a, b) in STILLE or a in ('river', 'stream', 'canal') for a, b in zip(s, c)], bool); u, _ = deler(rute(g[m]), np.zeros(m.sum()))
        if len(u):
            p = shapely.point_on_surface(u); o = inne(p) & (shapely.area(u) >= 400); u = shapely.simplify(u[o], 4); o = (shapely.get_type_id(u) == 3) & (shapely.area(u) >= 400); u = u[o]
            for q in u:   # one that lies mostly on the sea is the sea's
                x0, y0, x1, y1 = q.bounds; st = max(25., max(x1 - x0, y1 - y0) / 40); X, Y = np.meshgrid(np.arange(x0 + st / 2, x1 + st, st), np.arange(y0 + st / 2, y1 + st, st)); X, Y = X.ravel(), Y.ravel(); w = shapely.contains_xy(q, X, Y) & (X >= 0) & (X < K) & (Y >= 0) & (Y < K)
                v = mask[(Y[w] // 25).astype(int), (X[w] // 25).astype(int)] > 0; ut['sjoens vann' if w.any() and v.mean() < .6 else 'vann'] += 1
        m = fersk & (s == 'physical') & (c == 'waterfall') & (shapely.get_type_id(g) == 0); ut['fosser'] = int(inne(rute(g[m])).sum()) if m.any() else 0
    def navnet(n):
        if not n or not n.get('primary'): return None
        v = dict(n.get('common') or []); return next((v[q] for q in sprak if v.get(q)), None) or n['primary'].split(' / ')[0].split(' - ')[0]
    N = []
    def navn(g, art, nn):
        if not len(g): return
        p = rute(np.where(shapely.get_type_id(g) == 0, g, shapely.point_on_surface(g))); N.extend((a, n) for a, n, o in zip(art, nn, inne(p)) if o and n)
    m = np.array([c_ in SJONAVN for c_ in c], bool); navn(g[m], [1] * int(m.sum()), [navnet(n) for n, v in zip(k['names'], m) if v])
    g, k = les(d, 'divisions/division', boks, ['subtype', 'names']); m = np.array([s_ == 'locality' for s_ in k['subtype']], bool); navn(g[m], [0] * int(m.sum()), [navnet(n) for n, v in zip(k['names'], m) if v])
    g, k = les(d, 'base/land', boks, ['class', 'names']); art = {'island': 2, 'archipelago': 2, 'islet': 2, 'peak': 3, 'cape': 3}; m = np.array([c_ in art for c_ in k['class']], bool); navn(g[m], [art[c_] for c_, v in zip(k['class'], m) if v], [navnet(n) for n, v in zip(k['names'], m) if v])
    ut['navn'] = sorted(N); return ut

# the source's sea marks: {tile: [(x, y)]}, km
TEGN = re.compile('light_(major|minor)$|buoy_|beacon_|rock$|light_(vessel|float)$')
def merkene(d):
    import gzip; ut = {}
    with gzip.open(os.path.join(d, 'sjomerker-kilde.geojsonseq.gz'), 'rt', encoding='utf-8') as f:
        for l in f:
            q = json.loads(l.lstrip('\x1e')); c = q['geometry']['coordinates']
            if not TEGN.match(q['properties'].get('seamark:type') or ''): continue
            while isinstance(c[0][0] if isinstance(c[0], list) else 0, list): c = c[0]
            lo, la = np.array(c, float).reshape(-1, 2).mean(0); x, y = (float(v) for v in frame.to_nat(lo, la)); ut.setdefault((int(x // 50), int(y // 50)), []).append((x, y))
    return ut
def naer(S, M): return sum(any(np.hypot(x - a, y - b) < .06 for a, b in M) for x, y in S)   # those of the source's with a mark within 60 m (a light may be drawn as its building)

# ---- the source's bridges (km) with neither a built bridge nor a road within 12 m: a bridge lies whole in the tile of its middle, two decks
# side by side are one, and one shorter than 15 m is road. <nabo>: the built vectors of the tiles round it, {(dx, dy): z}
def broborte(broer, z, nabo):
    import shapely; P = [p for _, p in linjer(z['road'])]; ut = 0.
    for (dx, dy), v in {(0, 0): z, **nabo}.items(): P += [np.array(q[4:], float).reshape(-1, 2) + (dx * K, dy * K) for q in json.loads(v['bridge'] or b'[]')]
    L = np.array([shapely.linestrings(p) for p in P if len(p) > 1], object); T = shapely.STRtree(L)
    for p in broer: n = T.query(p, predicate='dwithin', distance=12); u = float(shapely.difference(p, shapely.union_all(shapely.buffer(L[n], 12))).length) if len(n) else float(p.length); ut += u if u > .5 else 0
    return ut / 1000

# ---- what may differ: nothing of what is counted by itself, a hundredth of the lengths (the lines are simplified) and of the water (an area
# at the limit of 400 m2, or at the edge of the sea). Gives what is wrong
def feil(k, b, lag):
    ut = [f'{q}: {b[q]} of {k[q]}' for q in ('bygg', 'brygger', 'moloer', 'kaier', 'fosser', 'merker') if b[q] != k[q]]
    ut += [f'{q}: {b[q]} of {k[q]}' for q in ('vann', 'elver') if abs(b[q] - k[q]) > 2 + .01 * k[q]]
    if abs(b['vei km'] - k['vei km']) > .5 + .015 * k['vei km']: ut.append(f'road: {b["vei km"]:.1f} of {k["vei km"]:.1f} km')
    a, c = collections.Counter(map(tuple, k['navn'])), collections.Counter(map(tuple, b['navn']))
    if a != c: ut.append(f'names: {sum((a - c).values())} lack, {sum((c - a).values())} are not the source\'s, such as {[n for _, n in list((a - c) + (c - a))[:3]]}')
    if b['bro borte km'] > .02: ut.append(f'bridges: {b["bro borte km"]:.2f} km of the source\'s have neither a bridge nor a road')
    if b['merker utenfor']: ut.append(f'marks: {b["merker utenfor"]} in the pack of another tile than their own')
    if lag['ulikt pakket']: ut.append(f'not in the packs as in the tile: {", ".join(lag["ulikt pakket"])}')
    if lag['sjo'] and lag['dybde'] < 1: ut.append(f'depth on {lag["dybde"]:.4f} of the sea')
    if lag['sjo'] and lag['som malt'] < .995: ut.append(f'the depth of ukflis.py on {lag["som malt"]:.4f} of the sea')
    if lag['land km2'] > 1 and lag['farge'] < .97: ut.append(f'satellite colour on {lag["farge"]:.3f} of the land')
    if lag['land km2'] > 1 and not lag['trekart']: ut.append('no tree map')
    return ut
def hoyest(h, mask): h = h[mask > 0].astype(float); return round(float(np.where(h < 20, h / 2, 10 + (h - 20) * 2).max())) if len(h) else 0   # m; the cells of the sea hold its bottom
def lagene(t, kyst, P):
    import coast, pack; L = coast.tile(*t); B = {**innhold(P['sim']), **innhold(P['view'])}; ulik = [q for q, (c, typ, _, _) in coast.GAME.items() if any(B.get((q, t[0] * 5 + i, t[1] * 5 + j)) != pack.encode(a, typ) for j, r in enumerate(np.split(np.asarray(L[q]).astype(pack.DT[typ]), 5)) for i, a in enumerate(np.split(r, 5, 1)))]; land = L['mask'] > 0; l50 = land.reshape(1000, 2, 1000, 2).any((1, 3)); sjo = ~l50; n = int(sjo.sum()); d = L['depth'] / 2.; f = os.path.join(HER, 'out', f'depth-{kyst}', f'{t[0]}_{t[1]}.npz')
    m = np.load(f)['z'] if os.path.exists(f) else np.full((1000, 1000), -32768, np.int16); v = sjo & (m > -32768); dekk = L['cover'] > 0
    return {'ulikt pakket': ulik, 'sjo': n, 'land km2': round(float(land.sum()) * .000625, 1), 'dybde': float((d[sjo] > 0).mean()) if n else 1., 'som malt': float((np.abs(d[v] + m[v] / 10.) <= 1 + np.abs(m[v]) / 10. * .03).sum() / n) if n else 1., 'farge': float((L['sy'] > 0)[dekk].mean()) if dekk.any() else 1.,
            'skog': round(float((L['trees'] > 0)[dekk].mean()) if dekk.any() else 0., 3), 'trekart': os.path.exists(os.path.join(HER, 'out', 'trees', f'{t[0]}_{t[1]}.npz')), 'laser km2': round(float(L.get('laser', 0)) * .000625, 1), 'hoyest': hoyest(L['hgt'], L['mask'])}
def _bit(a):
    t, kyst, d, sprak, S, P = a; import national; N = {(x, y): (q, P[q]) for x in (-1, 0, 1) for y in (-1, 0, 1) if (q := (t[0] + x, t[1] + y)) in P}; z = post(t, P[t]['vec'], ('bld', 'road', 'bridge', 'pier', 'water')); mask = np.load(os.path.join(national.OUT, 'tiles', f'{t[0]}_{t[1]}.npz'))['mask']
    nabo = {q: post(u, p['vec'], ('bridge',)) for q, (u, p) in N.items() if q != (0, 0)}; c = post(t, P[t]['chart'], ('names', 'marks')); M = merker(c['marks'])
    b = bygget(z, navnene(c['names'])); k = kilden(d, t, mask, sprak); b['tunnel km'], b['bro borte km'], k['bro borte km'] = 0., broborte(k.pop('broer'), z, nabo), 0.; lag = lagene(t, kyst, P[t])
    k['merker'], b['merker'] = len(S), naer(S, M + [m for q, (u, p) in N.items() if q != (0, 0) for m in merker(post(u, p['chart'], ('marks',))['marks'])] if S else []); k['merker utenfor'], b['merker utenfor'] = 0, sum((int(x // 50), int(y // 50)) != t for x, y in M); f = feil(k, b, lag); n = len(k['navn']); k['navn'], b['navn'] = n, len(b['navn']); return t, k, b, lag, f
def tell(kyst, T, ut=None, merker=None):
    import ov, ovarkiv, national, multiprocessing as mp; C = ov.COASTS[kyst]; d = ovarkiv.fetch(kyst); T = T or [tuple(t) for t in C['fliser']]; R = []; P = pakkene(os.path.join(national.OUT, 'game')); S = merkene(merker) if merker else {}
    uten = [t for t in T if {'sim', 'view', 'vec', 'chart'} - set(P.get(t, ()))]
    if uten: raise SystemExit(f'{len(uten)} tiles lack a pack: {uten[:5]}')
    with mp.get_context('spawn').Pool(min(3, os.cpu_count())) as pool:
        for r in pool.imap_unordered(_bit, [(t, kyst, d, C.get('navn') or [], S.get(t, []), P) for t in T]):
            R.append(r); print('OK  ' if not r[4] else 'FAIL', *r[0], {q: round(v, 1) if isinstance(v, float) else v for q, v in r[2].items()}, r[3], r[4] or '', flush=True)
    S = {q: [round(sum(r[i][q] for r in R), 1) for i in (1, 2)] for q in R[0][2]}; print('the source and the tiles:', json.dumps(S, ensure_ascii=False)); bad = [r for r in R if r[4]]; print(f'{len(R) - len(bad)} of {len(R)} tiles hold')
    if ut: json.dump({'kyst': kyst, 'sum': S, 'fliser': [{'flis': r[0], 'kilden': r[1], 'bygget': r[2], 'lag': r[3], 'feil': r[4]} for r in sorted(R)]}, open(ut, 'w'), ensure_ascii=False, indent=1)
    return len(bad)

# the heights' files when two of the tools' processes want the same one at once: the second opens its file between the first's last byte and
# the first's move. Run 6 had it: 46 596 cells of 200 m took the coarse heights, for the file stood empty and read as «no land here»
def hoydefilene(sjekk):
    import terrain, threading, tempfile, types; klar, aapnet, maalt = (threading.Event() for _ in range(3)); S, CD, flytt = terrain.S, terrain.CD, os.replace; sett = []
    class Svar:
        def __init__(s, kode=200): s.status_code = kode
        def raise_for_status(s):
            if s.status_code >= 400: raise OSError(s.status_code)
        @property
        def content(s):
            if threading.current_thread().name == 'den andre': aapnet.set(); maalt.wait(10)
            return b'x' * 1000
    def hent(*a, **k):
        if threading.current_thread().name == 'den andre': klar.wait(10)
        return Svar()
    def replace(a, b):
        if threading.current_thread().name != 'den andre': klar.set(); aapnet.wait(10)
        flytt(a, b)
        if threading.current_thread().name != 'den andre': sett.append(os.path.getsize(b)); maalt.set()
    with tempfile.TemporaryDirectory() as d:
        try:
            terrain.CD, terrain.S, os.replace = d, types.SimpleNamespace(get=hent), replace; B = threading.Thread(target=terrain.cop_file, args=(56, -5), name='den andre'); B.start(); p = terrain.cop_file(56, -5); B.join(); sjekk(sett == [1000] and os.path.getsize(p) == 1000 and len(os.listdir(d)) == 1, 'a heights\' file two fetch at once is never seen half written')
            os.replace = flytt; svar = {}
            for kode in (404, 403):
                terrain.S = types.SimpleNamespace(get=lambda *a, **k: Svar(kode))
                try: svar[kode] = os.path.getsize(terrain.cop_file(10, kode))
                except OSError: svar[kode] = 'stops'
            sjekk(svar == {404: 0, 403: 'stops'}, 'only «no such file» is no land, a refusal stops')
        finally: terrain.CD, terrain.S, os.replace = CD, S, flytt

def prove():
    from vectors import lines, varint; import chart, pack, tempfile; bad = 0
    def sjekk(ok, hva): nonlocal bad; bad += not ok; print('OK  ' if ok else 'FAIL', hva)
    b = bytearray(); lines(b, [(2, [(0, 0), (300, 400)]), (0, [(-500, 7), (-500, 1007)])]); L = linjer(bytes(b)); sjekk([(c, P.tolist()) for c, P in L] == [(2, [[0, 0], [300, 400]]), (0, [[-500, 7], [-500, 1007]])], 'the lines are read as they were written')
    w = bytearray(); [varint(w, v) for v in (3, 5, 1)]; z = {'bld': bytes(16), 'road': bytes(b), 'bridge': b'[[1,40,null,"yes",0,0,40,0]]', 'pier': bytes(b), 'water': bytes(w)}
    # the same through a pack as coast.py and kystramme.py write them: two tiles' worth, the marks laid in afterwards
    import kystramme; nm = [[1, 2, 0, 1, 'Wick', 0], [300, 40000, 2, 0, 'Còrnaig', -5]]; M = {'lights': [[-199.9, 1200.1, 'x']], 'marks': [[-198., 1201., 'L']], 'rocks': [[-130., 1201.], [-500., 1201.]]}; U = {'mask': np.zeros((2000, 2000), np.uint8)}
    with tempfile.TemporaryDirectory() as d:
        pack.write_tiles([(x, 24, U, dict({n: (v, 1) for n, v in z.items()}, names=(chart.names_bytes(nm), 2, 'chart'))) for x in (-4, -3)], {'mask': (.025, 'u8', 'sim', None)}, os.path.join(d, 'game')); f = os.path.join(d, 'm.json'); json.dump(M, open(f, 'w')); les_ = lambda: [merker(post(t, p['chart'], ('marks',))['marks']) for t, p in sorted(pakkene(os.path.join(d, 'game')).items())]
        u = les_(); k = kystramme.merker(d, f); v = les_(); kystramme.merker(d, f); p = pakkene(os.path.join(d, 'game'))[(-4, 24)]; sjekk(u == [[], []] and k == 0 and v == les_() == [[[-199.9, 1200.1], [-198., 1201.]], [[-130., 1201.]]] and len(os.listdir(os.path.join(d, 'game'))) == 7, 'the marks are in their own tile\'s pack, once, and nowhere before they are laid in')
        sjekk(post((-4, 24), p['vec'], tuple(z)) == z and navnene(post((-4, 24), p['chart'], ('names',))['names']) == [(0, 'Wick'), (2, 'Còrnaig')], 'the packs are read as they were written')
    sjekk((naer([(1., 1.), (5., 5.)], [[1.03, 1.04]]), naer([(1., 1.)], [])) == (1, 0), 'a mark of the source with none near it in the packs is found')
    hoydefilene(sjekk); g = bygget(z, [(0, 'Wick')]); g['merker'] = 4; g['merker utenfor'] = 0; sjekk((g['bygg'], g['brygger'], g['moloer'], g['kaier'], g['vann'], g['elver'], g['fosser'], g['navn']) == (2, 1, 0, 1, 3, 5, 1, [(0, 'Wick')]) and abs(g['vei km'] - 1.5) < 1e-9 and g['bro km'] == .04, 'a tile is counted')
    from shapely.geometry import LineString; sjekk([round(broborte([LineString(p)], z, {(1, 0): z}), 3) for p in (((0, 5), (40, 5)), ((30, 40), (60, 80)), ((5e4, 0), (50040, 0)), ((0, 900), (40, 900)))] == [0, 0, 0, .04], 'a bridge with none is found, not one of the neighbour\'s')
    sjekk(hoyest(np.array([40, 8, -900], np.int16), np.array([1, 1, 0])) == 50, 'the highest point is the land\'s')
    g['bro borte km'] = 0.; k = dict(g, navn=list(g['navn'])); lag = {'ulikt pakket': [], 'sjo': 5, 'land km2': 9, 'dybde': 1., 'som malt': 1., 'farge': 1., 'trekart': True}; sjekk(feil(k, g, lag) == [], 'a tile like its source holds')
    for q, v in (('bygg', 1), ('brygger', 0), ('kaier', 2), ('fosser', 0), ('vann', 9), ('vei km', .5), ('bro borte km', .04), ('merker', 0), ('merker utenfor', 1), ('navn', [(0, 'Week')]), ('navn', [])): sjekk(len(feil(k, dict(g, **{q: v}), lag)) == 1, f'{q} {v} is found')
    for q, v in (('dybde', .99), ('som malt', .9), ('farge', .5), ('trekart', False), ('ulikt pakket', ['depth'])): sjekk(len(feil(k, g, dict(lag, **{q: v}))) == 1, f'{q} {v} is found')
    return bad
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['prove']: sys.exit(1 if prove() else 0)
    if not a: sys.exit('<coast> [tx,ty ...] [--ut fil.json] | prove')
    if os.environ.get('KYST_KYST') != a[0]: sys.exit(f'set KYST_KYST={a[0]}: the tiles of another coast would be read')
    v = lambda n: a[a.index(n) + 1] if n in a else None; sys.exit(1 if tell(a[0], [tuple(map(int, t.split(','))) for t in a[1:] if re.fullmatch(r'-?\d+,-?\d+', t)], v('--ut'), v('--merker')) else 0)
