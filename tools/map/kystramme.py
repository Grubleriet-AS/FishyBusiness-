# The overview of another coast than Norway's (VK5 del b, step 348, 02.01.2027; docs/planer/verden.md): what the game shows and sails by
# where no tile is loaded. Norway's is in src/data/map, which every player fetches, and it stays as it is until the coast is opened:
# this one goes with the coast's own release, as the folder ramme/ beside game/.
#   KYST_KYST=skottland python3 tools/map/kystramme.py lag      out/national-<coast>/ramme/: one pack 'core' with the coarse blocks (land1k,
#                                      dc1k, expo2k, deep) that are new or not as the game's, one 'chart0' with the whole coast line at
#                                      300 m, and the packs 'far' (heights and land at 200 m) of the tiles there
#   python3 tools/map/kystramme.py maal <coast's folder>     the overview against the tiles' own land (25 m, read from the finished packs): the sea
#                                      it has as land and the land it has as sea, as the game's is today and with the coast's; 1 when the coast's is off
#   python3 tools/map/kystramme.py merker <coast's folder> <marks.json[.gz]>   the sea marks (the release 'sjomerker' of kyster.json) into the
#                                      chart packs of the coast's own tiles, where the game reads them; made again they take the old ones' place
#   python3 tools/map/kystramme.py med <coast's folder> <base> <out>   the base (src/data/map, or game.py's out/game) with the coast
#                                      joined in: its tiles with their sea marks, and its overview; the base itself is not touched
# The blocks are the 100 km blocks the coast's tiles lie in, so the frame grows by those south of y 1 800 and no others: a place without a
# block is off the map (inFrame in core/01-world.js). The land is the coast's own at 200 m (national.py xtiles: without the groups of
# islands that had filled their sounds, 4.9f in kart-og-terreng.md), and round it the game's.
# Before anything is written, the distances and the openness are worked out from the game's own land as it is today and held against the
# game's own blocks: the same, or it stops.
import os, sys, json, shutil, zlib, time, hashlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import frame, game, pack, rett
SRC = game.SRC; X0, X1, Y0, Y1 = -1100, 400, 700, 2020   # the window the distances (127 km) and the rays (150 km) are worked out in, km
LAG = {'land1k': 100, 'dc1k': 100, 'expo2k': 50, 'deep': 100}

def deler(d, pk): h, r = game.read(d, pk); return h, [(b[0], b[1], b[2], r[b[3]:b[3] + b[4]], *b[5:]) for b in h['blocks']]
def skriv(d, kind, navn, tile, B):
    off = np.cumsum([0] + [len(b[3]) for b in B]); return game.write(d, kind, navn, [({'tile': list(tile), 'blocks': [[b[0], b[1], b[2], int(o), len(b[3]), *b[4:]] for b, o in zip(B, off)]}, b''.join(b[3] for b in B))])
def en(man, kind): return [p for p in man['packs'] if p['kind'] == kind][0]
def blokker(fl): return sorted({(tx // 2, ty // 2) for tx, ty in fl})

def spillets():   # the game's core as it is: {(layer, bx, by): values}, unpacked when asked for
    from grupper import unmed
    man = json.load(open(os.path.join(SRC, 'manifest.json'))); B = {(b[0], b[1], b[2]): b[3] for b in deler(SRC, en(man, 'core'))[1]}
    return man, B, lambda l, bx, by: unmed(zlib.decompress(B[(l, bx, by)], -15), man['layers'][l]['n'], man['layers'][l]['type']) if (l, bx, by) in B else None

def grovland(man, les):   # the game's land on 1 km cells over the window: land1k, and where that is left out (inside the old frame) land200
    L = np.zeros((Y1 - Y0, X1 - X0), bool)
    for by in range(Y0 // 100, 18):
        for bx in range(X0 // 100, X1 // 100):
            v = les('land1k', bx, by)
            if v is None: w = [[les('land200', bx * 2 + i, by * 2 + j) for i in (0, 1)] for j in (0, 1)]; v = np.block(w).reshape(100, 5, 100, 5).sum((1, 3)) >= 13
            L[by * 100 - Y0:by * 100 - Y0 + 100, bx * 100 - X0:bx * 100 - X0 + 100] = v > 0
    return L

def havdyp(bx, by, v):   # the depth on 1 km cells (10 m steps): the game's where it has any, else EMODnet's model; and the coast's own where it has most of a cell
    import ukflis
    if v is None:
        q = (np.arange(300) + .5) / 3; X, Y = np.meshgrid(bx * 100 + q, by * 100 + q); lon, lat = frame.to_ll(X, Y); la, lo = np.floor(lat).astype(int), np.floor(lon).astype(int); z = np.zeros(X.shape, np.float32); os.makedirs(ukflis.EMO, exist_ok=True)
        for a, o in sorted(set(zip(la.ravel().tolist(), lo.ravel().tolist()))):
            ukflis._emo((a, o)); E = np.load(os.path.join(ukflis.EMO, f'{a}_{o}.npz'))['z']; m = (la == a) & (lo == o); z[m] = E[np.clip(((a + 1 - lat[m]) * 960).astype(int), 0, 959), np.clip(((lon[m] - o) * 960).astype(int), 0, 959)] / 10
        z = z.reshape(100, 3, 100, 3); d = np.where((z > 0).sum((1, 3)) >= 5, 0, np.clip(-z, 0, None).mean((1, 3)))
    else: d = v * 10.
    n = 0; import national
    for ty in (by * 2, by * 2 + 1):
        for tx in (bx * 2, bx * 2 + 1):
            f = os.path.join(HERE, 'out', f'depth-{national.KYST}', f'{tx}_{ty}.npz')
            if not os.path.exists(f): continue
            z = np.load(f)['z']; ok = (z != -32768) & (z != 0); s = np.where(ok, np.maximum(-z / 10., 0), 0).reshape(50, 20, 50, 20).sum((1, 3)); c = ok.reshape(50, 20, 50, 20).sum((1, 3)); m = c >= 200
            u = d[(ty - by * 2) * 50:(ty - by * 2) * 50 + 50, (tx - bx * 2) * 50:(tx - bx * 2) * 50 + 50]; n += int(m.sum()); u[m] = s[m] / c[m]
    return np.where(d > .5, np.clip(np.ceil(d / 10), 1, 255), 0).astype(np.uint8), n

def kystlinje(man, boks, ymax):   # the coast line at 300 m: the game's, and inside the coast's box its own instead (chart.py coast0)
    import chart, national; from shapely import from_wkb, intersection, make_valid, box as sbox; from shapely.geometry.polygon import orient
    h, B = deler(SRC, en(man, 'chart0')); A = [q for b in B if b[0] == 'coast0' for q in rett.decode(zlib.decompress(b[3], -15))]; km2 = lambda R: round(sum((1 if c == 0 else -1) * abs(sum(x * v - u * y for (x, y), (u, v) in zip(P, P[1:] + P[:1]))) / 2e4 for c, P in R))
    def inne(P): lo, la = frame.to_ll(np.array([p[0] for p in P]) / 100, np.array([p[1] for p in P]) / 100); return ((lo > boks[0]) & (lo < boks[2]) & (la > boks[1]) & (la < boks[3])).any()
    i = [inne(P) for c, P in A]; seen = set(); ny = []; fb = sbox(frame.FRAME[0] - 50, frame.FRAME[1] - 50, frame.FRAME[2] + 50, ymax + 50); wx0, wy0, wx1, wy1 = national.xwin(national.KYST)
    for cy in range(wy0, wy1, 100):
        for cx in range(wx0, wx1, 100):
            b = frame.Region('c', cx // 10, cy // 10, cx // 10 + 10, cy // 10 + 10).lonlat_box(1); b = (max(b[0], boks[0]), max(b[1], boks[1]), min(b[2], boks[2]), min(b[3], boks[3]))
            t = chart.features('base/land', b, ['geometry', 'subtype'], wide='polar') if b[0] < b[2] and b[1] < b[3] else None
            if t is None or not t.num_rows: continue
            wk = t.column('geometry').to_numpy(zero_copy_only=False)
            for w, g, s in zip(wk, from_wkb(wk), t.column('subtype').to_pylist()):
                if s != 'land' or hash(w) in seen or g is None or g.geom_type not in ('Polygon', 'MultiPolygon'): continue
                seen.add(hash(w)); m = intersection(make_valid(chart.nat(g)), fb).simplify(.3)
                for q in getattr(m, 'geoms', [m]):
                    if q.is_empty or q.geom_type != 'Polygon' or q.area < .2: continue
                    q = orient(q, 1.); R = [(c, [(round(x * 100), round(y * 100)) for x, y in list(r.coords)[:-1]]) for c, r in [(0, q.exterior)] + [(1, r) for r in q.interiors] if len(r.coords) > 3]
                    if inne(R[0][1]): ny += R   # (the archive's row groups reach outside the box: the Continent is the game's)
    ut = [q for q, j in zip(A, i) if not j] + ny; print(f'coast0: {sum(i)} of {len(A)} rings ({km2([q for q, j in zip(A, i) if j])} km2) for {len(ny)} ({km2(ny)} km2)')
    return [(*b[:3], pack.raw_deflate(rett.encode(ut)), len(ut)) if b[0] == 'coast0' else b for b in B]

def lag():
    import national
    k = national.KYST; fl = [tuple(t) for t in national.xtiles()]; BL = blokker(fl); man, B, les = spillets(); t0 = time.time(); ut = os.path.join(national.OUT, 'ramme'); assert k and max(by for bx, by in BL) < 19
    L = grovland(man, les); bare = np.zeros((L.shape[0] // 2, L.shape[1] // 2), bool); S = lambda bx, by, q: (slice((by * 100 - Y0) // q, (by * 100 - Y0 + 100) // q), slice((bx * 100 - X0) // q, (bx * 100 - X0 + 100) // q))
    for b in BL: bare[S(*b, 2)] = True
    # as the game is today: the same land has to give the same blocks (its frame ends at y 1 800)
    D, E = national.grovt(L[:1800 - Y0], bare[:(1800 - Y0) // 2]); d = {l: np.concatenate([np.abs(les(l, *b).astype(int) - A[S(*b, q)]).ravel() for b in BL if b[1] < 18]) for l, A, q in (('dc1k', D, 1), ('expo2k', E, 2))}
    print('the game\'s own blocks worked out again:', {l: f'{int((v > 0).sum())} of {len(v)} cells differ, by {v.max()} of 255 at most' for l, v in d.items()}, round(time.time() - t0), 's', flush=True)
    if any(v.max() > 2 or (v > 0).mean() > 1e-3 for v in d.values()): raise SystemExit('the overview is not worked out as the game\'s')   # (a ray's sums round otherwise from another corner)
    # the coast's own land inside its box
    wx0, wy0, wx1, wy1 = national.xwin(k); x0, x1, y0, y1 = max(wx0, X0), min(wx1, X1), max(wy0, Y0), min(wy1, Y1); M = national.xland_box(k, x0 * 5, y0 * 5, (x1 - x0) * 5, (y1 - y0) * 5); M = M.reshape(y1 - y0, 5, x1 - x0, 5).sum((1, 3)) >= 13
    X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); lo, la = frame.to_ll(X, Y); boks = national.XAREAS[k]; i = (lo > boks[0]) & (lo < boks[2]) & (la > boks[1]) & (la < boks[3]); N = L.copy(); N[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0][i] = M[i]
    v = [S(*b, 1) for b in BL if b[1] < 18]; print('land there today', sum(int(L[s].sum()) for s in v), 'km2; the coast\'s', sum(int(N[s].sum()) for s in v), 'km2; land that is sea', sum(int((L[s] & ~N[s]).sum()) for s in v), 'km2, sea that is land', sum(int((N[s] & ~L[s]).sum()) for s in v), 'km2')
    D, E = national.grovt(N, bare); ny = []; rap = {}; dyp = 0
    for l, A, q in (('land1k', N.astype(np.uint8), 1), ('dc1k', D, 1), ('expo2k', E, 2), ('deep', None, 1)):
        for b in BL:
            g = les(l, *b)
            if A is None: a, n = havdyp(*b, g); dyp += n
            else: a = A[S(*b, q)]
            r = rap.setdefault(l, [0, 0, 0])
            if g is not None and (g == a).all(): continue
            r[0 if g is None else 1] += 1; z = pack.raw_deflate(pack.encode(a, man['layers'][l]['type'])); r[2] += len(z); ny.append((l, *b, z))
    print('blocks (new, changed, bytes):', rap, '; the coast\'s own depth in', dyp, 'km2', round(time.time() - t0), 's', flush=True)
    if os.path.exists(ut):
        for f in os.listdir(ut): os.remove(os.path.join(ut, f))
    os.makedirs(ut, exist_ok=True); packs = []
    def legg(kind, navn, t, R): fn, h, n = skriv(ut, kind, navn, t, R); packs.append(dict(file=fn, hash=h, kind=kind, tile=list(t), box=[t[0] * 50, t[1] * 50, t[0] * 50 + 50, t[1] * 50 + 50] if kind == 'far' else None, bytes=n))
    legg('core', k, (0, 0), ny); ymax = (max(by for bx, by in BL) + 1) * 100; legg('chart0', k, (0, 0), kystlinje(man, boks, ymax)); print('the coast line', round(time.time() - t0), 's', flush=True)
    # the far heights: every tile of the blocks with land that has the sea in it or next to it
    import concurrent.futures as cf; T = [(bx * 2 + i, by * 2 + j) for bx, by in BL for i in (0, 1) for j in (0, 1)]; J = []
    for t in T:
        m = national.xland_box(k, t[0] * 250 - 250, t[1] * 250 - 250, 750, 750) > 0
        if m[250:500, 250:500].any() and not m.all(): J.append((t, m[250:500, 250:500]))
    with cf.ProcessPoolExecutor(3) as P:
        for (t, m), h in zip(J, P.map(_fjern, J)): legg('far', f'{t[0]}-{t[1]}', t, [('far', *t, pack.raw_deflate(pack.med16(h))), ('land200x', *t, pack.raw_deflate(m.astype(np.uint8).tobytes()))])
    lay = {l: dict(man['layers'][l], ny=round((ymax - frame.WIDE[1]) / man['layers'][l]['c'])) for l in LAG}; q = dict(c=.2, ix0=round(frame.WIDE[0] / .2), iy0=round(frame.WIDE[1] / .2), nx=round((frame.WIDE[2] - frame.WIDE[0]) / .2), ny=round((ymax - frame.WIDE[1]) / .2), n=250, kind='far'); lay |= {'far': dict(q, type='i16', dec='hgt'), 'land200x': dict(q, type='u8', dec=None)}
    json.dump(dict(v=2, kyst=k, frame='utm33', block=frame.BLOCK, tile=frame.TILE, ymax=ymax, layers=lay, packs=packs), open(os.path.join(ut, 'manifest.json'), 'w'), separators=(',', ':'))
    print(json.dumps({'ut': os.path.relpath(ut, HERE), 'far': len(J), 'kb': {x: round(sum(p['bytes'] for p in packs if p['kind'] == x) / 1000) for x in ('core', 'chart0', 'far')}, 's': round(time.time() - t0)}))
def _fjern(a): import national; (t, m) = a; return national.farxt(*t, m, True)

def maal(fra):   # the cells of 1 km that are three quarters the other way in the tiles
    from grupper import unmed
    G, R = os.path.join(fra, 'game'), os.path.join(fra, 'ramme'); nat, ram = (json.load(open(os.path.join(d, 'manifest.json'))) for d in (G, R)); n = nat['layers']['mask']['n']; man, B, les = spillets()
    K = {(b[1], b[2]): np.frombuffer(zlib.decompress(b[3], -15), np.uint8).reshape(100, 100) for b in deler(R, en(ram, 'core'))[1] if b[0] == 'land1k'}; r = {'the game\'s today': [0, 0], 'the coast\'s': [0, 0]}; antall = uten = 0
    for p in nat['packs']:
        if p['kind'] != 'sim': continue
        for l, bx, by, z, *_ in deler(G, p)[1]:
            if l != 'mask': continue
            m = unmed(zlib.decompress(z, -15), n, nat['layers']['mask']['type']).reshape(10, n // 10, 10, n // 10).mean((1, 3)); k = (bx // 10, by // 10); g = les('land1k', *k); antall += 100; uten += 100 * (g is None)
            for A, u in ((g, r['the game\'s today']), (K.get(k, g), r['the coast\'s'])):
                if A is not None: v = A[by % 10 * 10:by % 10 * 10 + 10, bx % 10 * 10:bx % 10 * 10 + 10]; u[0] += int(((v == 1) & (m < .25)).sum()); u[1] += int(((v == 0) & (m > .75)).sum())
                elif A is None and u is r['the coast\'s']: raise SystemExit(f'the overview has no block {k}')
    for q, (a, b) in r.items(): print(f'{q}: {a} km2 of sea as land, {b} km2 of land as sea, of {antall - (uten if q.startswith("the game") else 0)} km2')
    return int(sum(r['the coast\'s']) > antall // 10000)

# ---- the sea marks in the coast's own packs, as game.py lays Norway's in the game's: each tile's as the entry 'marks' of its chart pack
def merker(d, f):
    G = os.path.join(d, 'game'); man = json.load(open(os.path.join(G, 'manifest.json'))); T = man['tile']; BT = T // man['block']; MK = game.marks_by_tile(T, f); n = dict.fromkeys(('lights', 'marks', 'rocks'), 0)
    for p in man['packs']:
        if p['kind'] != 'chart': continue
        t = tuple(p['tile']); j = MK.get(t); B = [b for b in deler(G, p)[1] if b[0] != 'marks']
        if j: B.append(('marks', t[0] * BT, t[1] * BT, pack.raw_deflate(json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode()), sum(map(len, j.values())))); n = {k: n[k] + len(j[k]) for k in n}
        fn, h, b = skriv(G, 'chart', f'{t[0]}-{t[1]}', t, B)
        if fn != p['file']: os.remove(os.path.join(G, p['file'])); p.update(file=fn, hash=h, bytes=b)
    man['packs'].sort(key=lambda p: p['file']); json.dump(man, open(os.path.join(G, 'manifest.json'), 'w'), separators=(',', ':')); print('in the packs:', json.dumps(n)); return int(not sum(n.values()))

# ---- the coast joined into a folder of map packs
def med(fra, base, ut):
    man = json.load(open(os.path.join(base, 'manifest.json'))); G = os.path.join(fra, 'game'); R = os.path.join(fra, 'ramme'); nat, ram = (json.load(open(os.path.join(d, 'manifest.json'))) for d in (G, R)); T = man['tile']; BT = T // man['block']
    assert all(m['frame'] == man['frame'] and m['tile'] == T and m['block'] == man['block'] for m in (nat, ram)) and nat['profile'] == 'game'
    os.makedirs(ut); k = ram['kyst']; L = man['layers']
    for m in (nat, ram):   # each layer as far as either reaches
        for n, a in m['layers'].items():
            b = L.get(n)
            if b is None: L[n] = a; continue
            assert all(a.get(q) == b.get(q) for q in ('c', 'n', 'type', 'kind', 'dec')), n
            x, y = min(a['ix0'], b['ix0']), min(a['iy0'], b['iy0']); L[n] = dict(b, ix0=x, iy0=y, nx=max(a['ix0'] + a['nx'], b['ix0'] + b['nx']) - x, ny=max(a['iy0'] + a['ny'], b['iy0'] + b['ny']) - y)
    have = {}
    for d, m in ((G, nat), (R, ram)):
        for p in m['packs']:
            if p['kind'] not in ('core', 'chart0'): have[(p['kind'], *p['tile'])] = (d, p)
    packs = []
    for p in man['packs']:
        ti = [tuple(t) for t in p.get('tiles', [p['tile']])]; bort = [t for t in ti if (p['kind'], *t) in have]
        if p['kind'] in ('core', 'chart0'):
            h, B = deler(base, p); q = {(b[0], b[1], b[2]): b for b in deler(R, en(ram, p['kind']))[1]}; B = [q.pop((b[0], b[1], b[2]), b) for b in B] + list(q.values()); f, hh, n = skriv(ut, p['kind'], '0-0', p['tile'], B); packs.append(dict(p, file=f, hash=hh, bytes=n)); continue
        if not bort:
            try: os.link(os.path.join(base, p['file']), os.path.join(ut, p['file']))
            except OSError: shutil.copyfile(os.path.join(base, p['file']), os.path.join(ut, p['file']))
            packs.append(p); continue
        igjen = [t for t in ti if t not in bort]
        if not igjen: continue
        h, B = deler(base, p); q = 1 if p['kind'] == 'far' else BT; B = [b for b in B if (b[1] // q, b[2] // q) not in bort]; f, hh, n = skriv(ut, p['kind'], f'r{igjen[0][0]}-{igjen[0][1]}', igjen[0], B); packs.append(dict(p, file=f, hash=hh, bytes=n, tile=list(igjen[0]), tiles=[list(t) for t in igjen]))
    gr = {}
    for (kind, *t), (d, p) in sorted(have.items()):
        g = game.GROUP.get(kind)
        if g: gr.setdefault((kind, t[0] // g, t[1] // g), []).append((t, d, p)); continue
        shutil.copyfile(os.path.join(d, p['file']), os.path.join(ut, p['file'])); packs.append(dict(p))
    for (kind, gx, gy), mem in sorted(gr.items()):
        B = []
        for t, d, p in mem: B += deler(d, p)[1]
        f, hh, n = skriv(ut, kind, f'{k[:2]}{gx}-{gy}', mem[0][0], B); tl = [list(t) for t, *_ in mem]; xs, ys = zip(*tl); packs.append(dict(file=f, hash=hh, kind=kind, tile=tl[0], tiles=tl, box=[min(xs) * T, min(ys) * T, (max(xs) + 1) * T, (max(ys) + 1) * T], bytes=n))
    packs.sort(key=lambda p: p['file']); man.update(packs=packs, tiles=sorted({tuple(t) for t in man.get('tiles', [p['tile'] for p in man['packs'] if p['kind'] == 'sim'])} | {(t[1], t[2]) for t in have if t[0] == 'sim'}), src=man.get('src', '') + ' and ' + k)
    json.dump(man, open(os.path.join(ut, 'manifest.json'), 'w'), separators=(',', ':')); print(json.dumps({'ut': ut, 'filer': len(packs) + 1, 'mb': round(sum(p['bytes'] for p in packs) / 1e6, 1), 'biter': len(man['tiles'])}))

if __name__ == '__main__':
    if sys.argv[1] == 'lag': lag()
    elif sys.argv[1] == 'maal': sys.exit(maal(sys.argv[2]))
    elif sys.argv[1] == 'merker': sys.exit(merker(*sys.argv[2:]))
    elif sys.argv[1] == 'med': med(*sys.argv[2:])
    else: sys.exit('lag | maal | merker | med')
