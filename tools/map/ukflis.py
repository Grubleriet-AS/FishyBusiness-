# The depth of a British coast on the game's 50 m cells (VK5, step 346, docs/planer/verden.md): the UKHO surveys of the release
# ukdybde-<n> (tools/verden/ukdybde.py) as they are, and where nothing is surveyed what the surveys teach about a shore like that one.
# EMODnet's European model is not enough there: near Shetland it is built on GEBCO or on land heights alone in four gaps out of ten,
# and 6 m wrong as a rule. The tiles come out as Kartverket's do (dybde.py: decimetres, negative under the sea, -32768 on land), so
# coast.py reads them as they are. Everything below is kept in out/ and cache/, and made once.
#   python3 tools/map/ukflis.py malt <dir>                every survey on the 50 m cells, once each, into out/uk50/ (<dir> holds the
#                                                         release's files, or the tars unpacked: <id>.zip and <id>.npz)
#   python3 tools/map/ukflis.py kilder <coast>            the land, its heights, EMODnet's model and what that is built on, 50 m cells
#   python3 tools/map/ukflis.py prover <coast>            what is known round cells whose survey is held back (15-20 min for Scotland)
#   python3 tools/map/ukflis.py flis <coast> [tx,ty ...]  the tiles, into out/depth-<coast>/
#   python3 tools/map/ukflis.py port <coast> tx,ty ...    how wrong those tiles are (the plan's gate, point 1): a quarter of the
#                                                         surveys held back at a time, from the map and from what the model learns;
#                                                         --fremmed: by a model that has seen nothing at all of the tiles; --feil
#                                                         puts a fault in, which must not pass
#   python3 tools/map/ukflis.py prove                     the checks of this file, without network
# Both sources count from the lowest tide (chart datum; EMODnet's model from the lowest astronomical tide), so nothing is moved.
import os, sys, io, re, json, time, glob, shutil, tarfile, hashlib, subprocess, multiprocessing as mp
import numpy as np
from scipy import ndimage
HER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HER, os.path.join(HER, '..', 'verden')]
import frame
OUT = os.path.join(HER, 'out'); MALT = os.path.join(OUT, 'uk50'); ND = -32768; C = 50.0; W = 1 << 20   # a cell is (iy + W/2) * W + ix + W/2

def merke(*A): return hashlib.sha256(b''.join(np.ascontiguousarray(a).tobytes() for a in A)).hexdigest()[:12]   # the fingerprint each step prints: two builds that should be alike are, when these are

# ---- each survey on the 50 m cells
# the files of the release: {id: (path, offset, size, kind)}; a tar is read in place, not unpacked
def filer(d):
    F = {}
    for p in sorted(glob.glob(os.path.join(d, '**', '*'), recursive=True)):
        if p.endswith('.tar'):
            with tarfile.open(p) as t:
                for m in t:
                    if m.name.endswith(('.zip', '.npz')): F[os.path.basename(m.name)[:-4]] = (p, m.offset_data, m.size, m.name[-3:])
        elif p.endswith(('.zip', '.npz')): F.setdefault(os.path.basename(p)[:-4], (p, 0, os.path.getsize(p), p[-3:]))
    return F

# a 10 m grid (decimetres) -> its cells in the frame: key, sum of the depths, the shoalest, soundings, 10 m cells
def celler(S, M, N, q):
    from pyproj import Transformer, CRS
    T = Transformer.from_crs(q['crs'], 25833, always_xy=True); ut = []
    if abs(CRS(q['crs']).ellipsoid.semi_major_metre - 6378137) > .5:   # an older datum comes out 65-120 m away when its shift is left out (see laser.py). One survey has the British grid with the shift in the file (Arinagour on Coll, 3 m from the Ordnance Survey's own); any other is refused
        m = q['x0'] + S.shape[1] / 2 * q['dx'], q['y0'] + S.shape[0] / 2 * q['dy']; e, n = T.transform(*m); x, y = frame.to_nat(*Transformer.from_crs(27700, 4326, always_xy=True).transform(*m)); d = np.hypot((e - frame.E0) / 1000 - x, (frame.N1 - n) / 1000 - y) * 1000
        if not d < 10: raise ValueError(f"the grid {str(q['crs'])[:60]} is not on WGS84 or ETRS89 and comes out {d:.0f} m from the British grid's place")
    for a in range(0, S.shape[0], 1000):
        i, j = np.nonzero(S[a:a + 1000] != ND)
        if not len(i): continue
        e, n = T.transform(q['x0'] + (j + .5) * q['dx'], q['y0'] + (i + a + .5) * q['dy']); ok = np.isfinite(e) & np.isfinite(n); i, j, e, n = i[ok], j[ok], e[ok], n[ok]
        k = (np.floor((frame.N1 - n) / C).astype(np.int64) + W // 2) * W + np.floor((e - frame.E0) / C).astype(np.int64) + W // 2
        ut.append(slaa(k, S[a:a + 1000][i, j].astype(np.float64), M[a:a + 1000][i, j], N[a:a + 1000][i, j].astype(np.int64), np.ones(len(k), np.int64)))
    return slaa(*[np.concatenate(v) for v in zip(*ut)]) if ut else None
def slaa(k, s, m, n, c):
    o = np.argsort(k, kind='stable'); k = k[o]; i = np.flatnonzero(np.r_[True, k[1:] != k[:-1]])
    return k[i], np.add.reduceat(s[o], i), np.maximum.reduceat(m[o], i), np.add.reduceat(n[o], i), np.add.reduceat(c[o], i)

def en(a):
    import zipfile, tempfile, ukdybde as U
    i, (p, off, size, kind) = a; ut = os.path.join(MALT, i + '.npz')
    if os.path.exists(ut): return i, 0, ''
    try:
        with open(p, 'rb') as f: f.seek(off); b = io.BytesIO(f.read(size))
        R = []
        if kind == 'npz':
            z = np.load(b)
            for n, q in enumerate(json.loads(str(z['meta']))): R.append(celler(z[f'mean{n}'], z[f'shoal{n}'], z[f'n{n}'], q))
        else:
            z = zipfile.ZipFile(b); N = z.infolist(); B = [x for x in N if x.filename.lower().endswith('.bag')]
            with tempfile.TemporaryDirectory(dir=MALT) as d:
                for x in B: g = z.extract(x, d); R.append(celler(*U.rutenett(g, d))); os.remove(g)
                for x in [] if B else [x for x in N if x.filename.lower().endswith('.csv.zip')]:
                    with zipfile.ZipFile(z.open(x)) as y:
                        for j in y.infolist():
                            if j.filename.lower().endswith('.csv'): r = U.punkter(y.open(j), d); R += [celler(*r)] if r else []
        R = [r for r in R if r]
        if not R: return i, 0, 'no soundings'
        k, s, m, n, c = slaa(*[np.concatenate(v) for v in zip(*R)])
        np.savez_compressed(ut + '.del.npz', k=k, z=np.round(s / c).astype(np.int16), topp=m.astype(np.int16), n=np.minimum(n, 65535).astype(np.uint16), c=np.minimum(c, 255).astype(np.uint8)); os.replace(ut + '.del.npz', ut); return i, len(k), ''
    except Exception as e: return i, 0, f'{type(e).__name__} {e}'

def malt(d, bare=None):
    os.makedirs(MALT, exist_ok=True); F = filer(d); t0 = time.time(); feil = []; n = 0
    for m in glob.glob(os.path.join(d, 'ukdybde.json')): shutil.copy(m, MALT)   # what each survey is and when
    J = sorted(((i, v) for i, v in F.items() if not bare or i in bare), key=lambda x: -x[1][2])
    with mp.get_context('spawn').Pool(int(os.environ.get('KYST_ARB', 3)), maxtasksperchild=20) as P:
        for q, (i, k, f) in enumerate(P.imap_unordered(en, J)):
            n += k; feil += [(i, f)] if f else []
            if f: print('FAILED', i, f, flush=True)
            if q % 50 == 49: print(q + 1, 'of', len(J), 'surveys,', n, 'cells,', round(time.time() - t0), 's', flush=True)
    print(len(J), 'surveys,', n, 'cells,', len(feil), 'failed,', round(time.time() - t0), 's'); return feil


# ---- the coast's window: whole arrays over the coast's tiles and one tile round them
UK = os.path.join(OUT, 'ukmodell'); EMO = os.path.join(HER, 'cache', 'emodnet'); FOLD = 4; PAD = 200; NAER, FJERN = 20, 60   # cells: 10 km of padding; 1 and 3 km from land
def kyst(k): return json.load(open(os.path.join(HER, 'kyster.json'), encoding='utf-8'))['kyster'][k]
class Vindu:
    def __init__(s, k):
        s.k = k; s.fl = [tuple(t) for t in kyst(k)['fliser']]; xs, ys = zip(*s.fl); s.x0, s.y0 = min(xs) - 1, min(ys) - 1; s.nx, s.ny = (max(xs) + 2 - s.x0) * 1000, (max(ys) + 2 - s.y0) * 1000
        s.alle = [(x, y) for y in range(s.y0, max(ys) + 2) for x in range(s.x0, max(xs) + 2) if any(abs(x - a) <= 1 and abs(y - b) <= 1 for a, b in s.fl)]
    def bit(s, tx, ty, q=1000): i, j = (ty - s.y0) * q, (tx - s.x0) * q; return slice(i, i + q), slice(j, j + q)
    # a tile's part of a whole array with PAD cells round it (q cells a tile), f outside
    def ta(s, A, tx, ty, f=0, q=1000):
        P = PAD * q // 1000; i, j = (ty - s.y0) * q - P, (tx - s.x0) * q - P; n = q + 2 * P; ut = np.full((n, n), f, A.dtype); a, b = max(i, 0), max(j, 0); B = A[a:max(i + n, 0), b:max(j + n, 0)]; ut[a - i:a - i + B.shape[0], b - j:b - j + B.shape[1]] = B; return ut

# ---- the sources round the surveys: the land (Overture, 50 m), its heights (Terrarium z9, 200 m), EMODnet's mean depth (1/960 degree,
# decimetres, a degree a file) and what each cell of it is built on: 3 a survey, 2 GEBCO, 1 land heights alone, 0 nothing (filled in)
def _land(a):
    k, tx, ty = a; import ov; from region import fill, polys_of
    b = frame.Region('l', tx * 5, ty * 5, tx * 5 + 5, ty * 5 + 5).lonlat_box(.5); q = kyst(k)['boks']; b = (max(b[0], q[0]), max(b[1], q[1]), min(b[2], q[2]), min(b[3], q[3]))
    if b[0] >= b[2] or b[1] >= b[3]: return (tx, ty), None
    t = ov.features('base/land', b, ['geometry', 'subtype'])
    if t is None or not t.num_rows: return (tx, ty), None
    return (tx, ty), fill(polys_of(t, lambda s: s == 'land'), .025, tx * 2000, ty * 2000, 2000, 2000).reshape(1000, 2, 1000, 2).max((1, 3)) > 0
def _emo(a):
    import requests, rasterio
    la, lo = a; f = os.path.join(EMO, f'{la}_{lo}.npz')
    for k in range(5):
        if os.path.exists(f): return
        try:
            r = requests.get('https://ows.emodnet-bathymetry.eu/wcs', params=[('service', 'WCS'), ('version', '2.0.1'), ('request', 'GetCoverage'), ('coverageId', 'emodnet__mean'), ('format', 'image/tiff'), ('subset', f'Lat({la},{la + 1})'), ('subset', f'Long({lo},{lo + 1})')], timeout=120)
            r.raise_for_status()
            with rasterio.open(io.BytesIO(r.content)) as g: z = g.read(1)
            if z.shape != (960, 960): raise ValueError(f'{z.shape} cells')
            np.savez_compressed(f + '.del.npz', z=np.clip(np.round(z * 10), -32000, 32000).astype(np.int16)); os.replace(f + '.del.npz', f)
        except Exception as e:
            if k == 4: raise SystemExit(f'EMODnet {a}: {e!r}'[:200])
            time.sleep(3 * k + 1)
def _bygd(a):
    import requests
    la, lo = a; f = os.path.join(EMO, f'kilder_{la}_{lo}.json')
    for k in range(5):
        if os.path.exists(f): return
        try:
            r = requests.get('https://ows.emodnet-bathymetry.eu/wfs', params=dict(service='WFS', version='1.0.0', request='GetFeature', typeName='emodnet:source_references', outputFormat='application/json', srsName='EPSG:4326', maxFeatures=20000, CQL_FILTER=f"release='2024' AND BBOX(geom,{lo},{la},{lo + 2},{la + 1})"), timeout=120)
            r.json(); open(f + '.del', 'w').write(r.text); os.replace(f + '.del', f)
        except Exception as e:
            if k == 4: raise SystemExit(f'EMODnet sources {a}: {e!r}'[:200])
            time.sleep(3 * k + 1)
# the degrees a coast's tiles touch, 10 km of padding with them
def grader(V):
    ut = set()
    for tx, ty in V.fl: b = frame.Region('g', tx * 5 - 1, ty * 5 - 1, tx * 5 + 6, ty * 5 + 6).lonlat_box(0); ut |= {(a, o) for a in range(int(np.floor(b[1])), int(np.floor(b[3])) + 1) for o in range(int(np.floor(b[0])), int(np.floor(b[2])) + 1)}
    return sorted(ut)
def klasse(i): return 1 if i.startswith('Coastal_heights') else 2 if i.startswith('GEBCO') else 3
def kilder(k):
    import concurrent.futures as cf, terrain; from shapely.geometry import shape; from region import fill
    V = Vindu(k); os.makedirs(UK, exist_ok=True); os.makedirs(EMO, exist_ok=True); t0 = time.time(); D = grader(V); D2 = sorted({(a, o - 1 + o % 2) for a, o in D})
    with cf.ThreadPoolExecutor(5) as ex: list(ex.map(_emo, D)); list(ex.map(_bygd, D2))
    print('EMODnet', round(time.time() - t0), 's', flush=True); L = np.zeros((V.ny, V.nx), bool); H = np.zeros((V.ny // 4, V.nx // 4), np.int16); K = np.zeros((V.ny, V.nx), np.uint8); G = {}
    with mp.get_context('spawn').Pool(3) as P:
        for t, m in P.imap_unordered(_land, [(k, *t) for t in V.alle]):
            if m is not None: L[V.bit(*t)] = m
    for a, o in D2:
        for x in json.load(open(os.path.join(EMO, f'kilder_{a}_{o}.json')))['features']:
            if x['geometry']: G[x['id']] = shape(x['geometry']), klasse(x['properties']['identifier'])
    q = (np.arange(250) + .5) * .2
    for t in V.alle:
        X, Y = np.meshgrid(t[0] * 50 + q, t[1] * 50 + q); lon, lat = frame.to_ll(X.ravel(), Y.ravel()); H[V.bit(*t, 250)] = np.clip(np.round(terrain.sample(lon, lat, 9).reshape(250, 250)), 0, 2000)
        r = frame.Region('t', t[0] * 5 - 1, t[1] * 5 - 1, t[0] * 5 + 6, t[1] * 5 + 6).lonlat_box(0); u = K[V.bit(*t)]
        for c in (1, 2, 3):
            g = [g for g, d in G.values() if d == c and g.bounds[2] >= r[0] and g.bounds[0] <= r[2] and g.bounds[3] >= r[1] and g.bounds[1] <= r[3]]
            if g: u[fill(g, .05, t[0] * 1000, t[1] * 1000, 1000, 1000) > 0] = c
    np.savez_compressed(os.path.join(UK, f'{k}-kilder.npz'), land=np.packbits(L, axis=1), h=H, bygd=K); print('land', round(L.sum() * .0025), 'km2, built on', np.bincount(K.ravel()).tolist(), round(time.time() - t0), 's', 'fingerprint', merke(L, H, K), 'EMODnet', merke(*[np.load(os.path.join(EMO, f'{a}_{o}.npz'))['z'] for a, o in D]))

# ---- the surveys as one picture. A cell has the newest survey that sounded it well (at least five soundings on four 10 m cells); an older
# or sparser one only fills in. The surveys are also dealt into FOLD heaps, the parts of one commission (HI1782 Block 2, Block 3) in the same
def haug(s): m = re.search(r'HI ?\d+', s['title']); return int(hashlib.sha256((m.group(0) if m else s['id']).encode()).hexdigest(), 16) % FOLD
def legg(Z, T, q, d, t): s = t | ~T[q]; Z[q[s]] = d[s]; T[q] |= t
def bilde(V, hauger=False):
    meta = os.path.join(MALT, 'ukdybde.json'); J = {s['id']: s for s in json.load(open(meta, encoding='utf-8'))['surveys']}; n = V.ny * V.nx; A = [(np.full(n, ND, np.int16), np.zeros(n, bool)) for _ in range(FOLD if hauger else 1)]; ukj = [f for f in os.listdir(MALT) if f.endswith('.npz') and f[:-4] not in J]
    if ukj: raise SystemExit(f'{len(ukj)} surveys in out/uk50 are not in {meta}: {ukj[:3]}')
    for i in sorted((f[:-4] for f in os.listdir(MALT) if f.endswith('.npz')), key=lambda i: (J[i]['to'], i)):
        z = np.load(os.path.join(MALT, i + '.npz')); k = z['k']; y = k // W - W // 2 - V.y0 * 1000; x = k % W - W // 2 - V.x0 * 1000; m = (y >= 0) & (y < V.ny) & (x >= 0) & (x < V.nx)
        if m.any(): legg(*A[haug(J[i]) if hauger else 0], y[m] * V.nx + x[m], z['z'][m], (z['n'][m] >= 5) & (z['c'][m] >= 4))
    A = [a.reshape(V.ny, V.nx) for a, _ in A]; return A if hauger else A[0]

# ---- what is known round a cell
# the smoothest surface through the known cells (Laplace), from coarse to fine
def flate(K, V, it=30):
    n = K.shape[0]
    if n > 40:
        m = n // 2; k = K[:2 * m, :2 * m].reshape(m, 2, m, 2); v = np.where(K, V, 0)[:2 * m, :2 * m].reshape(m, 2, m, 2); c = k.sum((1, 3))
        U = np.pad(np.kron(flate(c > 0, np.where(c > 0, v.sum((1, 3)) / np.maximum(c, 1), 0).astype(np.float32), it), np.ones((2, 2), np.float32)), ((0, n - 2 * m), (0, n - 2 * m)), mode='edge')
    else: U = np.full(K.shape, V[K].mean() if K.any() else 0, np.float32); it = 400
    U = np.where(K, V, U).astype(np.float32); kj = np.array([[0, .25, 0], [.25, 0, .25], [0, .25, 0]], np.float32)
    for _ in range(it): U = np.where(K, V, ndimage.convolve(U, kj, mode='nearest'))
    return U
# the same through the sea alone, round the headlands and into the voes, on 100 m cells: the way to the nearest known cell (cells of 50 m)
# and its value, and the smoothest surface. A voe no known water reaches is -1
def sjovei(K, V, sjo):
    from scipy.sparse import coo_matrix, diags; from scipy.sparse.csgraph import dijkstra; from scipy.sparse.linalg import cg
    m = K.shape[0] // 2; q = lambda a: a.reshape(m, 2, m, 2); s = q(sjo).any((1, 3)); K = K & sjo; c = q(K).sum((1, 3)); v = (q(np.where(K, V, 0)).sum((1, 3)) / np.maximum(c, 1))[s]; k = c[s] > 0; N = int(s.sum()); f2 = np.ones((2, 2), np.float32)
    ut = [np.full((m, m), x, np.float32) for x in (400, -1, -1)]
    if k.any():
        nr = np.full((m, m), -1); nr[s] = np.arange(N); E = [(a[z], b[z]) for a, b in ((nr[1:].ravel(), nr[:-1].ravel()), (nr[:, 1:].ravel(), nr[:, :-1].ravel())) for z in [(a >= 0) & (b >= 0)]]; i, j = [np.concatenate(x) for x in zip(*E)]
        G = coo_matrix((np.ones(2 * len(i)), (np.r_[i, j], np.r_[j, i])), (N, N)).tocsr(); d, _, fra = dijkstra(G, indices=np.flatnonzero(k), min_only=True, return_predecessors=True); naadd = np.isfinite(d); x = np.where(naadd, v[np.maximum(fra, 0)], -1); u = naadd & ~k; ut[0][s] = np.minimum(d * 2, 400); ut[1][s] = x
        if u.any(): A = G[u]; D = np.asarray(A.sum(1)).ravel(); x = x.astype(float); x[u] = cg(diags(D) - A[:, u], A[:, k] @ v[k], x0=x[u], rtol=1e-3, maxiter=400, M=diags(1 / D))[0]
        ut[2][s] = x
    return [np.kron(a, f2) for a in ut]
RING = [(0, 1.5), (1.5, 3.1), (3.1, 5.1), (5.1, 8.1), (8.1, 12.1), (12.1, 17.1), (17.1, 24.1), (24.1, 40)]; MIDT = np.array([1, 2.2, 4, 6.5, 10, 14.5, 20.5, 32])   # cells from land
TREKK = ('to land', 'to a known depth', 'smoothest', 'EMODnet', 'EMODnet 400 m', 'built on', 'to a survey', 'width 1 km', 'width 3 km', 'land 2 km', 'land 6 km', 'height 2 km', 'height 6 km', 'mean height', 'nearest depth',
         'mean depth', 'share known', 'depth at 300 m', 'depth at 1 km', 'land 10 km', 'shore profile 1 km', 'its weight', 'shore profile 4 km', 'its weight 4', 'width 10 km', 'way through the sea', 'nearest that way', 'through the sea', 'through the sea, share')
# land, g the surveyed depth (m, NaN where none), E EMODnet's, bygd what that is built on, h the land's height (200 m cells)
# to twelve bits (1 in 4096 or better): numpy's exp, and so the weights of every smoothing, has its last digit from the processor, and the learning
# makes metres of one digit in one cell. The trees cut each feature in 255 steps, so they lose nothing by it
def grovt(x): m, e = np.frexp(x); return np.ldexp(np.round(m * 4096) / 4096, e).astype(np.float32)
def trekk(land, g, E, bygd, h):
    n = land.shape[0]; sea = ~land; k = np.isfinite(g) & sea; dl = ndimage.distance_transform_edt(sea).astype(np.float32) if land.any() else np.full((n, n), 999, np.float32); e3 = (bygd == 3) & sea & ~k & (E > 0); kj = k | e3; EE = np.maximum(E, 0)
    V = np.where(k, np.nan_to_num(g), np.where(e3, E, 0)).astype(np.float32); V = np.maximum(V, 0); stor = np.full((n, n), 2000.)
    if kj.any(): dk, (a, b) = ndimage.distance_transform_edt(~kj, return_indices=True); dn = V[a, b]
    else: dk = stor; dn = np.zeros((n, n), np.float32)
    ds = ndimage.distance_transform_edt(~k) if k.any() else stor; langt = sea & ~kj & (dl > 40) & (dk > 20); H = flate(land | kj | langt, np.where(langt, EE, V))
    gf = lambda a, s: ndimage.gaussian_filter(a.astype(np.float32), s, truncate=2.5); se = sea.astype(np.float32); mk = gf(kj, 16)
    def ring(a, b): q = kj & (dl > a) & (dl <= b); w = gf(q, 40); return np.where(w > 1e-4, gf(V * q, 40) / np.maximum(w, 1e-4), -1)
    l = land.astype(np.float32); f4 = np.ones((4, 4), np.float32); u = lambda a: np.kron(a, f4); h = np.maximum(h, 0).astype(np.float32)
    ut = [dl, np.minimum(dk, 400), H, E, gf(EE * se, 8) / np.maximum(gf(se, 8), .02), np.where(k, 3, bygd), np.minimum(ds, 400), ndimage.maximum_filter(dl, 21), ndimage.maximum_filter(dl, 61), ndimage.uniform_filter(l, 41), ndimage.uniform_filter(l, 121),
          u(ndimage.maximum_filter(h, 11)), u(ndimage.maximum_filter(h, 31)), u(ndimage.uniform_filter(h, 11)), dn, np.where(mk > 1e-3, gf(V * kj, 16) / np.maximum(mk, 1e-3), -1), mk, ring(4, 8), ring(14, 26), ndimage.uniform_filter(l, 199)]
    # the shore's profile: the known bottom as far from land as here, along the same shore (the mean within about 1 and 4 km), 200 m cells
    q = np.sqrt(V); r = np.clip(np.interp(dl, MIDT, np.arange(8)), 0, 7); a = np.floor(r).astype(int); fr = (r - a).astype(np.float32); b = np.minimum(a + 1, 7); y, x = np.meshgrid(*[np.repeat(np.arange(n // 4), 4)] * 2, indexing='ij'); d4 = lambda x: x.reshape(n // 4, 4, n // 4, 4).sum((1, 3))
    for s in (5, 20):
        M = [kj & (dl > lo) & (dl <= hi) for lo, hi in RING]; A = np.stack([ndimage.gaussian_filter(d4(q * m), s, truncate=2.5) for m in M]); B = np.stack([ndimage.gaussian_filter(d4(m.astype(np.float32)), s, truncate=2.5) for m in M])
        T = A[a, y, x] * (1 - fr) + A[b, y, x] * fr; w = B[a, y, x] * (1 - fr) + B[b, y, x] * fr; ut += [np.where(w > 1e-5, (T / np.maximum(w, 1e-5)) ** 2, -1), w]   # the weight as it is, no logarithm of it: the trees only ask for the order, and numpy's logarithm is another on another processor
    ut.append(np.kron(ndimage.maximum_filter(dl[::4, ::4], 51), f4))
    # the known bottom through the water: its depth, and as a share of what the known cells there are for their distance from land
    ref = np.interp(dl, MIDT, np.sqrt(MIDT)).astype(np.float32); ut += [*sjovei(kj, V, sea)[:2], sjovei(kj | langt, np.where(langt, EE, V), sea)[2]]; x = sjovei(kj, V / np.maximum(ref, 1), sea)[2]; ut.append(np.where(x < 0, -1, x * ref)); return np.stack([grovt(x) for x in ut], -1), dl

# ---- everything a tile is made from, and the model
# EMODnet's depth on a padded tile (m, positive down), from its degrees (E, its north and west edges la and lo). To 1/64 m: the last digits
# of a longitude are the processor's own, and one cell that differs by them is another model (02.01.2027: one in two million did off Peterhead)
def emoflate(E, la0, lo0, tx, ty):
    n = 1000 + 2 * PAD; m = np.arange(0, n + 20, 20) - 9.5; X, Y = np.meshgrid(tx * 50 + (m - PAD) * .05, ty * 50 + (m - PAD) * .05); lo, la = frame.to_ll(X, Y); q = (np.mgrid[0:n, 0:n].astype(np.float32) + 10) / 20   # each 20th cell, straight between
    lo, la = [ndimage.map_coordinates(v, q, order=1) for v in (lo, la)]; return (np.round(ndimage.map_coordinates(E, [(la0 - la) * 960 - .5, (lo - lo0) * 960 - .5], order=1, mode='nearest', output=np.float64) * -6.4) / 64).astype(np.float32)
class Kyst(Vindu):
    def __init__(s, k, hauger=False):
        super().__init__(k); z = np.load(os.path.join(UK, f'{k}-kilder.npz')); s.land = np.unpackbits(z['land'], axis=1)[:, :s.nx] > 0; s.h, s.bygd = z['h'], z['bygd']
        s.z = bilde(s); s.hauger = bilde(s, True) if hauger else None
        D = grader(s); s.la, s.lo = max(a for a, _ in D) + 1, min(o for _, o in D); s.E = np.full(((s.la - min(a for a, _ in D)) * 960, (max(o for _, o in D) + 1 - s.lo) * 960), 0, np.int16)
        for a, o in D: s.E[(s.la - 1 - a) * 960:(s.la - a) * 960, (o - s.lo) * 960:(o + 1 - s.lo) * 960] = np.load(os.path.join(EMO, f'{a}_{o}.npz'))['z']
    def emodnet(s, tx, ty): return emoflate(s.E, s.la, s.lo, tx, ty)
    # the surveyed depth with one heap held back, or all of it; and the held back's
    def malt(s, tx, ty, uten=None):
        if uten is None: z = s.ta(s.z, tx, ty, ND); return np.where(z == ND, np.nan, z / -10.).astype(np.float32), None
        Z = [s.ta(a, tx, ty, ND) for a in s.hauger]; g = np.full(Z[0].shape, ND, np.int16)
        for i, a in enumerate(Z):
            if i != uten: g = np.where(g == ND, a, g)
        g[ndimage.binary_dilation(Z[uten] != ND, iterations=2)] = ND   # nor the edge next to it
        return [np.where(a == ND, np.nan, a / -10.).astype(np.float32) for a in (g, Z[uten])]
    def rundt(s, tx, ty): return s.ta(s.land, tx, ty), s.emodnet(tx, ty), s.ta(s.bygd, tx, ty), s.ta(s.h, tx, ty, q=250)
MIDTEN = slice(PAD, PAD + 1000)
def _prove(a):
    t, f = a; land, E, B, h = KY.rundt(*t); g, v = KY.malt(*t, f); mid = np.zeros(land.shape, bool); mid[MIDTEN, MIDTEN] = True; hel = mid & np.isfinite(v) & ~land
    if hel.sum() < 30: return None
    F, dl = trekk(land, g, E, B, h); r = np.random.default_rng([t[0] + 99, t[1], f]); ut = []
    for m, n in ((hel & (dl <= NAER), 3000), (hel & (dl > NAER) & (dl <= FJERN), 1200)):
        i = np.flatnonzero(m); w = len(i)
        if w >= 30: i = r.choice(i, min(w, n), replace=False); ut.append((F.reshape(-1, F.shape[-1])[i], v.ravel()[i], np.full(len(i), w / len(i)), np.tile((*t, f), (len(i), 1))))
    return [np.concatenate(x) for x in zip(*ut)] if ut else None
def prover(k):
    global KY
    KY = Kyst(k, True); t0 = time.time(); R = []; J = [(t, f) for t in KY.fl for f in range(FOLD)]
    with mp.get_context('fork').Pool(3) as P:
        for i, r in enumerate(P.imap(_prove, J, 2)):   # in the tiles' order, not as they finish: laer draws rows by number, so another order is another model (run 2 and 3 of the job, 02.01.2027: 4 % of the cells differed)
            if r: R.append(r)
            if i % 60 == 59: print(i + 1, 'of', len(J), round(time.time() - t0), 's', flush=True)
    F, v, w, t = [np.concatenate(x) for x in zip(*R)]; np.savez(os.path.join(UK, f'{k}-prover.npz'), F=F, v=np.maximum(v, 0), w=w, t=t); print(len(v), 'cells,', round(time.time() - t0), 's', 'fingerprint', merke(F), merke(v, w, t))

# learning uses OpenMP's threads, which a forked worker cannot take over (it hangs): the model is made in a process of its own
def modell(k, uten=(), hauger=(None,)):
    with mp.get_context('spawn').Pool(1) as P: return {f: P.apply(laer, (k, tuple(uten), f)) for f in hauger}
# trees on the square root of the depth, for the middle error, their settings chosen on Scotland without Shetland (the gate's tiles); four of them, each on its own draw.
# 'uten' are tiles whose heap 'haug' it must not have learned from (None: the tiles whole)
def laer(k, uten=(), haug=None, n=4, antall=160000):
    from sklearn.ensemble import HistGradientBoostingRegressor as G
    z = np.load(os.path.join(UK, f'{k}-prover.npz')); F, v, w, t = [z[a] for a in ('F', 'v', 'w', 't')]; inn = np.flatnonzero(~(np.isin(t[:, 0] * 1000 + t[:, 1], [a * 1000 + b for a, b in uten]) & ((t[:, 2] == haug) | (haug is None)))); w = np.sqrt(w) * (1 + 2 * (F[:, 5] < 3)); ut = []
    for i in range(n):
        j = np.random.default_rng(i).choice(inn, min(len(inn), antall), replace=False)
        ut.append(G(loss='absolute_error', max_iter=200, learning_rate=.05, max_leaf_nodes=31, min_samples_leaf=300, l2_regularization=1, max_features=.3, early_stopping=False, random_state=i).fit(F[j], np.sqrt(v[j]), sample_weight=w[j]))
    return ut
def gjett(M, F):
    from threadpoolctl import threadpool_limits
    with threadpool_limits(1): return np.mean([np.maximum(m.predict(F), 0) ** 2 for m in M], 0).astype(np.float32) if len(F) else np.zeros(0, np.float32)

# the guess made a sea floor: smooth, and running into the surveys at their edges, which stay as they are (land takes no part)
STIV = 1.5   # measured on Shetland: .1 costs half a metre of the typical error, 1.5 nothing against no smoothing at all
def jevn(u, fast, sjo, stiv=STIV, it=60):
    kj = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], np.float32); s = sjo.astype(np.float32); n = ndimage.convolve(s, kj, mode='nearest'); u0 = np.where(sjo, u, 0).astype(np.float32); u = u0
    for _ in range(it): u = np.where(fast | ~sjo, u0, (ndimage.convolve(u * s, kj, mode='nearest') + 4 * stiv * u0) / (n + 4 * stiv))
    return u
# a padded tile's sea floor (m) from what is surveyed: guessed to 3 km from land, EMODnet's model from there, both over the last km
def bunn(M, land, g, E, B, h, feil=False):
    F, dl = trekk(land, g, E, B, h); k = np.isfinite(g); m = ~land & ~k & (dl <= FJERN); d = np.where(k, np.nan_to_num(g), np.maximum(E, .5)).astype(np.float32); p = d.copy(); p[m] = gjett(M, F[m]); w = np.clip((FJERN - dl) / (FJERN - 40), 0, 1); d = np.where(m, p * w + d * (1 - w), d)
    if feil: d = np.where(k, d, np.roll(d, 20, 1))   # the fault that must not pass: the guess a kilometre off
    return np.maximum(jevn(d, k, ~land), .5), F, dl
# an islet or a skerry smaller than the cells can fall between them and be neither land nor shoal (30 named ones on Shetland, the Rumble a
# kilometre out): each under a hectare is half a metre deep where it lies, as Kartverket's depths have them in Norway
def skjaer(polys, tx, ty):
    ut = np.zeros((1000, 1000), bool)
    for p in polys:
        for q in getattr(p, 'geoms', [p]):
            b = q.bounds
            if (b[2] - b[0]) * 111 * np.cos(np.radians(b[1])) > .3 or (b[3] - b[1]) * 111 > .3: continue
            r = q.representative_point(); x, y = frame.to_nat(*np.array([*q.exterior.coords, (r.x, r.y)])[:, :2].T); i, j = np.floor((x - tx * 50) / .05).astype(int), np.floor((y - ty * 50) / .05).astype(int); m = (i >= 0) & (i < 1000) & (j >= 0) & (j < 1000)
            X, Y = x[:-1] - x[0], y[:-1] - y[0]
            if abs(X[:-1] @ Y[1:] - Y[:-1] @ X[1:]) / 2 <= .01: ut[j[m], i[m]] = True
    return ut
def _flis(a):
    k, t = a; land, E, B, h = KY.rundt(*t); g, _ = KY.malt(*t); d, F, dl = bunn(MO, land, g, E, B, h); c = MIDTEN, MIDTEN; z = np.where(land, ND, -np.maximum(np.round(d * 10), 5)).astype(np.int16)[c]; import ov; from region import polys_of
    H = ov.features('base/land', frame.Region('s', t[0] * 5, t[1] * 5, t[0] * 5 + 5, t[1] * 5 + 5).lonlat_box(.5), ['geometry', 'subtype']); z[(skjaer(polys_of(H, lambda s: s == 'land'), *t) if H is not None else False) & (z != ND)] = -5
    f = os.path.join(OUT, f'depth-{k}', f'{t[0]}_{t[1]}.npz'); np.savez_compressed(f + '.del.npz', z=z, malt=np.packbits(np.isfinite(g)[c])); os.replace(f + '.del.npz', f)
    n = ~land[c] & (dl[c] <= NAER); return t, round((~land[c]).mean(), 3), round((np.isfinite(g[c]) & n).sum() / max(n.sum(), 1), 3), round(float(d[c][~land[c]].max()) if (~land[c]).any() else 0, 1)
def flis(k, T):
    global KY, MO
    os.makedirs(os.path.join(OUT, f'depth-{k}'), exist_ok=True); t0 = time.time(); MO = modell(k)[None]; KY = Kyst(k); print('ready', round(time.time() - t0), 's', 'the model\'s fingerprint', merke(gjett(MO, provekyst()[3].reshape(-1, len(TREKK)))), flush=True)
    with mp.get_context('fork').Pool(3) as P:
        for t, sjo, malt, dyp in P.imap_unordered(_flis, [(k, t) for t in T or KY.fl]): print(*t, 'sea', sjo, 'surveyed within 1 km of land', malt, 'deepest', dyp, 'm', round(time.time() - t0), 's', flush=True)
    print(len(T or KY.fl), 'tiles, fingerprint', merke(*[np.load(os.path.join(OUT, f'depth-{k}', f'{x}_{y}.npz'))[a] for x, y in sorted(T or KY.fl) for a in ('z', 'malt')]))

# ---- the gate
def _port(a):
    t, f, feil = a; land, E, B, h = KY.rundt(*t); mid = np.zeros(land.shape, bool); mid[MIDTEN, MIDTEN] = True; g, v = KY.malt(*t, f); klasser = lambda F, m: F[m, 5].astype(int) * 100 + np.digitize(F[m, 0], [3.1, 6.1, 12.1]) * 10 + np.digitize(F[m, 1], [2.1, 6.1, 20.1])
    if f is None:   # the cells nobody has sounded, by what they are like; and all the sea within 1 km
        F, dl = trekk(land, g, E, B, h); n = mid & ~land & (dl <= NAER); return 'hull', klasser(F, n & ~np.isfinite(g)), int(n.sum())
    n = mid & ~land & np.isfinite(v); an = np.any([np.isfinite(KY.malt(*t, i)[1]) for i in range(FOLD) if i != f], 0) if n.any() else n
    if not n.any(): return None
    d, F, dl = bunn(MO.get(f) or MO[None], land, g, E, B, h, feil); n &= dl <= NAER; Z = [KY.malt(*t, i)[1] for i in range(FOLD) if i != f]; to = [np.abs(np.maximum(z, 0) - np.maximum(v, 0))[n & np.isfinite(z)] for z in Z]
    return 'prove', klasser(F, n), np.maximum(v, 0)[n], d[n], np.maximum(E, 0)[n], np.concatenate(to)
def persentil(x, w, p): i = np.argsort(x); c = np.cumsum(w[i]); return float(x[i][np.searchsorted(c, p * c[-1])])
# the plan's limits on what was measured: 3 m, and 5 % of the shoals. Shetland's twelve tiles and Orkney's ten have 3.1 m where nothing is
# surveyed (Jonas 02.01.2027: «godtar 3,1 m» on the 3.07 m measured on Shetland, and «Ja på alt» on Orkney's 3.01); every other coast, and
# either of them with a tile more, has the plan's 3
SHETLAND = {(-4, 23), (-3, 23), (-2, 23), (-5, 24), (-4, 24), (-3, 24), (-2, 24), (-5, 25), (-4, 25), (-3, 25), (-2, 25), (-4, 26)}
ORKNOYENE = {(-8, 26), (-7, 26), (-6, 26), (-5, 26), (-3, 26), (-8, 27), (-7, 27), (-6, 27), (-5, 27), (-4, 27)}
def grense(k, T): return 3.1 if k == 'skottland' and T and (set(T) <= SHETLAND or set(T) <= ORKNOYENE) else 3
def dom(ut, g=3):
    b = ut['the tiles']; ut['the limit where nothing is surveyed'] = g; ut['passes where nothing is surveyed'] = b['unsounded: typical error'] <= g and b['shoals under 10 m shown over 20 m'] <= .05; ut['passes as a whole'] = ut['all the sea within 1 km: typical error'] <= 3 and b['shoals under 10 m shown over 20 m'] <= .05; return ut
# the exit code: the surveyed cells carry the whole, so where nothing is surveyed has to pass by itself too
def kode(ut): return 0 if ut['passes where nothing is surveyed'] and ut['passes as a whole'] else 1
def port(k, T, feil=False, fremmed=False):
    global KY, MO
    t0 = time.time(); T = T or Vindu(k).fl; MO = modell(k, {(x + a, y + b) for x, y in T for a in (-1, 0, 1) for b in (-1, 0, 1)}, [None] * FOLD if fremmed else range(FOLD)); KY = Kyst(k, True); print('ready', round(time.time() - t0), 's', flush=True)
    with mp.get_context('fork').Pool(3) as P: R = [r for r in P.imap_unordered(_port, [(t, f, feil) for t in T for f in [None, *range(FOLD)]]) if r]
    H = np.concatenate([r[1] for r in R if r[0] == 'hull']); alt = sum(r[2] for r in R if r[0] == 'hull'); K, v, d, E, to = [np.concatenate([r[i] for r in R if r[0] == 'prove']) for i in range(1, 6)]; w = np.zeros(len(v)); tap = 0
    for c, n in zip(*np.unique(H, return_counts=True)):   # a held back cell counts as the share of the unsounded cells it is like
        m = K == c
        if m.sum() < 50: m = (K // 100 == c // 100) & (K % 10 == c % 10)
        if m.sum() < 50: tap += n; continue
        w[m] += n / m.sum()
    e = np.abs(d - v); g = v < 10; ut = {'cells within 1 km of land': alt, 'surveyed': round(1 - len(H) / alt, 3), 'like nothing held back': round(tap / max(len(H), 1), 3)}; hull = len(H) / alt
    for navn, x in (('the tiles', d), ('EMODnet alone', E)):
        e = np.abs(x - v); ut[navn] = {'unsounded: typical error': round(persentil(e, w, .5), 2), '90 % within': round(persentil(e, w, .9), 1), 'shoals under 10 m shown over 20 m': round(float(w[g & (x > 20)].sum() / w[g].sum()), 4)}
    a = np.r_[np.abs(d - v), to]; q = np.r_[w / w.sum() * hull, np.full(len(to), (1 - hull) / max(len(to), 1))]; ut['two surveys of the same place'] = round(float(np.median(to)), 2) if len(to) else None; ut['all the sea within 1 km: typical error'] = round(persentil(a, q, .5), 2); ut['all: 90 % within'] = round(persentil(a, q, .9), 1)
    dom(ut, grense(k, T)); print(json.dumps(ut, indent=1), round(time.time() - t0), 's'); return ut

# ---- the checks of this file
def proveemo(): return emoflate(np.random.default_rng(1).integers(-3000, 3001, (1920, 3840)).astype(np.int16), 59, -4, -6, 30)   # a model of two degrees by four off Peterhead whose every cell is its own, deep or high: near nought a last digit shows
def avtrykk(): return merke(provekyst()[3], proveemo())
def provekyst():   # a straight shore, 400 cells, the bottom known along its first 150
    n = 400; y, x = np.mgrid[0:n, 0:n]; land = x < 60; sann = np.where(land, 0, (x - 60) * .4).astype(np.float32); g = np.where((y < 150) & ~land, sann, np.nan)
    return land, sann, g, trekk(land, g, np.full((n, n), 5, np.float32), np.zeros((n, n), np.uint8), np.zeros((n // 4, n // 4), np.int16))[0]
def prove():
    bad = 0
    def sjekk(ok, hva, v=''):
        nonlocal bad; bad += not ok; print('OK  ' if ok else 'FAIL', hva, v)
    # an archipelago is not land, and its name stays (ov.uten_grupper): one island, and the group drawn over the sound beside it
    import ov, pyarrow as pa
    g = ov.uten_grupper(pa.table({'subtype': ['land', 'land', 'physical'], 'class': ['land', 'archipelago', 'peak'], 'names': ['', 'Shetland Islands', 'Ronas Hill']}), ['subtype', 'names']); sjekk(g.column('subtype').to_pylist() == ['land', 'archipelago', 'physical'] and g.column('names').to_pylist()[1] == 'Shetland Islands' and g.column_names == ['subtype', 'names'], 'an archipelago is not land, and keeps its name', g.column('subtype').to_pylist())
    # a skerry of 20 m is a shoal in its own cell and no other; an island of 200 m is left to the land
    from shapely import Polygon
    f = lambda x, y, r: Polygon([tuple(float(v) for v in frame.to_ll(x + a * r, y + b * r)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); q = skjaer([f(-124.985, 1212.525, .01), f(-110, 1220, .1)], -3, 24)
    sjekk(q.sum() == 1 and q[250, 500], 'a skerry between the cells is a shoal', (int(q.sum()), np.argwhere(q).tolist()))
    # through the sea alone: a wall of land between 10 m and 40 m, and each side keeps its own depth; the way round it is measured in the water; a lake has none
    K = np.zeros((80, 80), bool); K[:, 0] = K[:, -1] = True; V = np.where(np.arange(80) < 40, 10., 40.) * K; sj = np.ones((80, 80), bool); sj[:, 38:42] = False; sj[30:50, 10:30] = False; sj[38:42, 18:22] = True; d, x, A = sjovei(K, V, sj); B = flate(K, V.astype(np.float32), 200)
    sjekk(abs(A[40, 36] - 10) < .1 and abs(A[40, 43] - 40) < .1 and B[40, 36] > 15 and A[40, 20] == -1 and d[40, 34] > 40 and x[40, 34] == 10, 'the depth runs through the water and not across the land', (round(float(A[40, 36]), 1), round(float(A[40, 43]), 1), 'across it', round(float(B[40, 36]), 1), 'way', float(d[40, 34])))
    # a 10 m grid off Lerwick, 12.3 m deep with one shoal cell: the cells it fills, their mean and the shoalest
    S = np.full((40, 40), -123, np.int64); M = S.copy(); M[3, 3] = -40; N = np.full((40, 40), 2, np.int64); q = {'crs': 'EPSG:32630', 'x0': 603000, 'dx': 10, 'y0': 6670000, 'dy': -10}
    k, s, m, n, c = celler(S, M, N, q); sjekk(c.sum() == 1600 and n.sum() == 3200 and np.allclose(s / c, -123) and (m == -40).sum() == 1, 'a grid keeps its soundings, its mean and its shoal', (len(k), int(c.sum())))
    lo, la = frame.to_ll((k % W - W // 2 + .5) * .05, (k // W - W // 2 + .5) * .05); sjekk(abs(lo.mean() + 1.13) < .03 and abs(la.mean() - 60.15) < .03, 'and lies where it was taken', (round(float(lo.mean()), 3), round(float(la.mean()), 3)))
    # older datums: the British grid with its shift in the file (the survey of Arinagour on Coll) is taken, the same grid without it and ED50 are refused
    osgb = 'PROJCS["OSGB 1936 / British National Grid",GEOGCS["OSGB 1936",DATUM["1499",SPHEROID["1499",6377563.396,299.324964076198]%s],PRIMEM["Greenwich",0],UNIT["degree",0.0174532925199433]],PROJECTION["Transverse_Mercator"],PARAMETER["latitude_of_origin",49],PARAMETER["central_meridian",-2],PARAMETER["scale_factor",0.9996012717],PARAMETER["false_easting",400000],PARAMETER["false_northing",-100000],UNIT["metre",1]]'; g = []
    for crs in (osgb % ',TOWGS84[461.902,-114.553,581.923,1.778,0.478,2.63,-27.188]', osgb % '', 'EPSG:27700', 'EPSG:23030'):
        try: celler(S, M, N, {'crs': crs, 'x0': 122564.5, 'dx': 10, 'y0': 757007.5, 'dy': -10}); g.append('')
        except ValueError as e: g.append(str(e)[-60:])
    sjekk(not g[0] and all(g[1:]), 'a grid on an older datum is taken only when it comes out in its place', g)
    Z, T = np.full(4, ND, np.int16), np.zeros(4, bool); a = np.arange(4)
    legg(Z, T, a[:3], np.array([-10, -10, -10]), np.array([True, True, False])); legg(Z, T, a, np.array([-20, -20, -20, -20]), np.array([True, False, False, False])); sjekk(Z.tolist() == [-20, -10, -20, -20], 'the newest good survey counts, a sparse one only fills in', Z.tolist())
    sjekk(haug({'title': 'HI1782 Block 2', 'id': 'a'}) == haug({'title': '2024 HI1782 Block 3', 'id': 'b'}), 'the parts of one commission are held back together')
    land, sann, g, F = provekyst(); n = len(land); sjekk(F.shape == (n, n, len(TREKK)) and np.isfinite(F).all(), 'every cell has every feature', F.shape)
    i = TREKK.index('shore profile 4 km'); sjekk(abs(F[170, 90, i] - sann[170, 90]) < 2, 'the shore\'s profile is the neighbours\' depth as far from land', (round(float(F[170, 90, i]), 1), float(sann[170, 90])))
    # the same numbers on another kind of processor (numpy told to leave its newer instructions alone), else every build of the map is a little different
    f = lambda av, c='': subprocess.run([sys.executable, os.path.abspath(__file__), 'avtrykk'], env={**os.environ, 'NPY_DISABLE_CPU_FEATURES': av, 'GLIBC_TUNABLES': c}, capture_output=True, text=True).stdout.strip(); u = [avtrykk(), f(''), f('X86_V4 X86_V3'), f('X86_V4 X86_V3', 'glibc.cpu.hwcaps=-AVX2,-FMA,-FMA4,-AVX2_Usable,-FMA_Usable')]
    sjekk(len(set(u)) == 1, 'the features are the same on every processor, and with the C library\'s plain arithmetic', u)
    x = np.random.default_rng(2).random(200000, np.float32) * 50; d = (grovt(x) != grovt(np.nextafter(x, np.float32(99)))).mean(); sjekk(d < .002 and np.abs(grovt(x) / x - 1).max() < 1 / 4000, 'and a last digit that differs does not reach the learning', (float(d), float(np.abs(grovt(x) / x - 1).max())))
    k = np.isfinite(g); u = jevn(np.where(k, np.nan_to_num(g), 30), k, ~land, .1); sjekk((u[k] == g[k]).all(), 'the surveys stay as they are'); sjekk(abs(u[151, 100] - g[149, 100]) < abs(30 - g[149, 100]) * .75, 'and what is guessed runs into them', (round(float(g[149, 100]), 1), round(float(u[150, 100]), 1), round(float(u[160, 100]), 1)))
    # the gate's exit code: Shetland's 3.07 m where nothing is surveyed is red though the whole sea passes; both have to pass
    f = lambda hull, alt, grunn, g=3: kode(dom({'the tiles': {'unsounded: typical error': hull, 'shoals under 10 m shown over 20 m': grunn}, 'all the sea within 1 km: typical error': alt}, g)); u = [f(3.07, .5, .036), f(3, .5, .05), f(2.9, 3.1, .036), f(2.9, .5, .051)]
    sjekk(u == [1, 0, 1, 1], 'the gate does not pass on the surveyed cells alone', u)
    S, O = sorted(SHETLAND), sorted(ORKNOYENE); g = [grense('skottland', S), grense('skottland', S[:3]), grense('skottland', S + [(-4, 27)]), grense('skottland', []), grense('norge', S[:1]), grense('skottland', O), grense('skottland', O + [(-9, 26)]), grense('norge', O[:1])]
    sjekk(len(S) == 12 and len(O) == 10 and g == [3.1, 3.1, 3, 3, 3, 3.1, 3, 3] and {*S, *O} <= {tuple(t) for t in kyst('skottland')['fliser']}, 'only the twelve tiles of Shetland and the ten of Orkney have the limit of 3.1 m', g)
    u = [f(3.07, .5, .036, g[0]), f(3.11, .5, .036, g[0]), f(3.07, .5, .051, g[0]), f(3.07, 3.05, .036, g[0]), f(3.07, .5, .036, g[2])]
    sjekk(u == [0, 1, 1, 1, 1], 'with it the 3.07 m passes, and nothing else is let through', u)
    return bad

if __name__ == '__main__':
    a = sys.argv[1:]; T = [tuple(int(x) for x in t.split(',')) for t in a[2:] if re.fullmatch(r'-?\d+,-?\d+', t)]
    if a[:1] == ['malt'] and len(a) > 1: sys.exit(1 if malt(a[1], set(a[2:])) else 0)
    elif a[:1] == ['prove']: sys.exit(1 if prove() else 0)
    elif a[:1] == ['avtrykk']: print(avtrykk())
    elif len(a) > 1 and a[0] in ('kilder', 'prover'): globals()[a[0]](a[1])
    elif len(a) > 1 and a[0] == 'flis': flis(a[1], T)
    elif len(a) > 1 and a[0] == 'port': sys.exit(kode(port(a[1], T, '--feil' in a, '--fremmed' in a)))
    else: sys.exit('malt <dir> | kilder <coast> | prover <coast> | flis <coast> [tx,ty ...] | port <coast> [tx,ty ...] [--feil] | prove')
