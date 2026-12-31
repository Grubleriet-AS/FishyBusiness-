# The British depth surveys along a coast (VK5's ground, 29.12.2026, docs/planer/verden.md): UKHO's Seabed Mapping Service hands them out
# to a signed-in account only, so .github/workflows/ukdybde.yml fetches them and keeps them as a release ukdybde-<n>.
#   python3 tools/verden/ukdybde.py liste <coast>        the surveys that touch the coast's tiles (tools/map/kyster.json); no account
#   python3 tools/verden/ukdybde.py hent <coast> <dir>   signs in (UKHO_USER, UKHO_PASSWORD), fetches, shrinks and packs them into <dir>
#   python3 tools/verden/ukdybde.py prove                the checks of this file, without network and account
# A survey of 30 MB or less is kept as it came (<id>.zip, the licence inside). A larger one becomes 10 m cells (<id>.npz): `mean` and
# `shoal` (the shoalest, so no rock is lost) in dm, below water negative, ND = no sounding, and `n`, the number of soundings.
# Licence: UKHO Bathymetry Data Licence v1.0 (docs/planer/verden/lisenser.md). The log is public: nothing of the account is ever printed.
import sys, os, io, json, time, resource, zipfile, tarfile, tempfile, shutil, threading, multiprocessing as mp, base64, secrets, urllib.parse as U, urllib.request, concurrent.futures as cf
import numpy as np
HER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HER, '..', 'map'))
API = 'https://seabedmappingservice-live.azurewebsites.net/api/'; SITE = 'https://seabed.admiralty.co.uk'; INN = 'https://mgiaidprdb2c.b2clogin.com/'
APP = '5aeea2b8-3a8f-44bc-9b1c-c6b39d4a9f87'; SCOPE = 'https://mgiaidprdb2c.onmicrosoft.com/b074f352-4580-47b2-b9a5-e3c1f160c4db/access openid profile'   # the service's own page names them
STOR = 30e6; CELL = 10.0; ND = -32768; TAR = 1.85e9; SAMTIDIG = 3   # GitHub takes 2 GiB a file
MINNE = 4e9   # what one of the SAMTIDIG workers may hold in memory (the machine has 16 GB): one that asks for more fails with its own survey, not the machine with all of them, and is tried once more alone with SAMTIDIG times as much

# ---- the list
def liste(kyst):
    import frame
    from shapely import transform, unary_union, box
    from shapely.geometry import shape
    T = json.load(open(os.path.join(HER, '..', 'map', 'kyster.json'), encoding='utf-8'))['kyster'][kyst]['fliser']; A = unary_union([box(a * 50, b * 50, a * 50 + 50, b * 50 + 50) for a, b in T])
    x0, y0, x1, y1 = A.bounds; e = np.linspace(0, 1, 41); lo, la = frame.to_ll(np.r_[x0 + e * (x1 - x0), x0 + e * (x1 - x0), 0 * e + x0, 0 * e + x1], np.r_[0 * e + y0, 0 * e + y1, y0 + e * (y1 - y0), y0 + e * (y1 - y0)])
    f = os.path.join(HER, 'cache', 'ukho.json'); os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f): urllib.request.urlretrieve(API + 'featuremetadata', f + '.del'); os.replace(f + '.del', f)
    R = []; uten = 0
    for m in json.load(open(f, encoding='utf-8'))['data']['metadataDataset']:
        try: g = shape(m['derivedSpatialExtent']).buffer(0); b = g.bounds
        except Exception: uten += 1; continue
        if g.is_empty or b[3] < la.min() or b[1] > la.max() or b[2] < lo.min() or b[0] > lo.max(): continue
        if not transform(g, lambda c: np.column_stack(frame.to_nat(c[:, 0], c[:, 1]))).buffer(0).intersects(A): continue
        r = [q['spatialResolution'] for q in m.get('datasetSpatialResolutions') or [] if q['spatialResolutionType']['id'] == 1]
        R.append({'id': m['id'], 'title': m['resourceTitle'], 'from': m['startDate'][:10], 'to': m['endDate'][:10], 'res': min(r) if r else None, 'size': sum(d.get('size') or 0 for d in m['datafiles'])})
    print(kyst, len(T), 'tiles,', len(R), 'surveys,', round(sum(r['size'] for r in R) / 1e9, 1), 'GB;', uten, 'in the register have no area'); return R

# ---- the account: signed in once in a browser, as a person does; then a token an hour, asked for as the service's page asks. The session is in memory only
class Konto:
    def __init__(s, user, pw): s.hvem = user.encode(); s.lk = threading.Lock(); s.t, s.til, s.okt = None, 0, None; s._kjor(s._inn(user, pw))
    def _kjor(s, k): import asyncio; return asyncio.run(k)
    async def _inn(s, user, pw):
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            b = await p.chromium.launch(); c = await b.new_context(viewport={'width': 1280, 'height': 900}); g = await c.new_page()
            try:
                hvor = 'the front page'; await g.goto(SITE + '/', wait_until='domcontentloaded', timeout=60000)
                try: await g.click('#onetrust-reject-all-handler', timeout=15000)
                except Exception: pass
                await g.wait_for_timeout(1500); hvor = 'the sign-in window'
                async with c.expect_page(timeout=20000) as pi: await g.click('#signInButton', timeout=10000)
                q = await pi.value; hvor = 'the e-mail field'; await q.wait_for_selector('#signInEmail', timeout=30000); assert q.url.startswith(INN)
                await q.fill('#signInEmail', user); await q.click('#continue'); hvor = 'the password field'
                await q.wait_for_selector('input[type=password]:visible', timeout=30000); assert q.url.startswith(INN)
                await q.locator('input[type=password]:visible').first.fill(pw); await q.locator('button[type=submit]:visible, #next:visible, #continue:visible').first.click(); hvor = 'the answer (is the password right?)'
                for _ in range(40):
                    if q.is_closed(): break
                    await g.wait_for_timeout(1000)
                assert q.is_closed(); await g.wait_for_timeout(3000); s.okt = await c.storage_state()
            except Exception as e: raise SystemExit(f'the sign-in stopped at {hvor} ({type(e).__name__})') from None   # not the message: it can hold what was typed
            finally: await b.close()
    async def _ny(s):
        from playwright.async_api import async_playwright
        q = U.urlencode({'response_type': 'token', 'scope': SCOPE, 'client_id': APP, 'redirect_uri': SITE, 'state': secrets.token_hex(8), 'nonce': secrets.token_hex(8), 'prompt': 'none'})
        async with async_playwright() as p:
            b = await p.chromium.launch(); c = await b.new_context(storage_state=s.okt); g = await c.new_page()
            async def tom(r): await r.fulfill(status=200, content_type='text/html', body='<p>ok')
            try:
                await c.route(SITE + '/**', tom); await g.goto(INN + 'mgiaidprdb2c.onmicrosoft.com/b2c_1a_signin_spa/oauth2/v2.0/authorize?' + q, timeout=40000); await g.wait_for_timeout(800)
                f = dict(U.parse_qsl(U.urlsplit(g.url).fragment)); s.okt = await c.storage_state()
            except Exception as e: raise RuntimeError(f'no token ({type(e).__name__})') from None
            finally: await b.close()
        if 'access_token' not in f: raise RuntimeError('no token: ' + f.get('error', '?'))
        t = f['access_token']; return t, json.loads(base64.urlsafe_b64decode(t.split('.')[1] + '=='))['exp']
    def token(s):
        with s.lk:
            if s.til - time.time() < 420:
                s.t, s.til = s._kjor(s._ny())
                if os.environ.get('GITHUB_ACTIONS'): print('::add-mask::' + s.t, flush=True)
            return s.t
    def zip(s, i, f):   # one survey to the file f
        import requests
        with requests.post(API + 'features', headers={'Authorization': 'Bearer ' + s.token(), 'accept': 'application/zip'}, json={'featureIds': [i]}, stream=True, timeout=(30, 180)) as r:
            r.raise_for_status()
            with open(f, 'wb') as o:
                for b in r.iter_content(1 << 20): o.write(b)

# ---- the shrinking
def grense(n): resource.setrlimit(resource.RLIMIT_DATA, (int(n), int(n)))   # (the sheets below lie on the disk and are not counted)

def flate(h, w, t, d, tom=0):   # a sheet as wide as the survey, on the disk when d is given: one survey is spread so far that it has 1 500 million cells, 9 GB
    A = np.memmap(f'{d}/{len(os.listdir(d))}.flate', t, 'w+', shape=(h, w)) if d else np.zeros((h, w), t)
    if tom: A[:] = tom
    return A

def samle(D):   # lists of [k, sum, shoalest, number], together: one row for each cell k. D is emptied on the way: the longest lists have 20 million cells
    def rad(j):
        a = np.concatenate([q[j] for q in D])
        for q in D: q[j] = None
        return a
    k = rad(0); o = np.argsort(k, kind='stable'); k = k[o]; i = np.flatnonzero(np.r_[True, k[1:] != k[:-1]]); U = [k[i]]; del k
    for j, f in (1, np.add), (2, np.maximum), (3, np.add): U.append(f.reduceat(rad(j)[o], i))
    D[:] = [U]; return U

def tall(S, M): return {'deepest': int(S.min()) / 10, 'shoalest': int(M.max()) / 10} if len(S) else {}

def rutenett(p, d=None):   # a BAG grid, read a piece at a time
    import rasterio
    from rasterio.windows import Window
    with rasterio.Env(GDAL_CACHEMAX=256), rasterio.open(p) as r:
        res = abs(r.transform.a) * (111320 if r.crs and r.crs.is_geographic else 1); k = max(1, round(CELL / res)); H, W = r.height, r.width; h, w = -(-H // k), -(-W // k); st = max(1, 2048 // k) * k
        sy, sx = (max(1, (1 << 22) // W // k) * k, W) if r.block_shapes[0][1] > 2048 else (st, st)   # (a grid kept in whole rows is read in whole rows)
        S, M = flate(h, w, np.int16, d), flate(h, w, np.int16, d); C = flate(h, w, np.uint16, d); nd = r.nodata if r.nodata is not None else 1e6; g = r.transform; n = ant = 0; T = []
        for a in range(0, H, sy):
            for b in range(0, W, sx):
                hh, ww = min(sy, H - a), min(sx, W - b); e = r.read(1, window=Window(b, a, ww, hh)); ok = np.isfinite(e) & (e != nd) & (np.abs(e) < 12000); P = ((0, -hh % k), (0, -ww % k)); y, x = slice(a // k, (a + hh + k - 1) // k), slice(b // k, (b + ww + k - 1) // k)
                if not ok.any(): S[y, x] = ND; M[y, x] = ND; continue
                ok = np.pad(ok, P); e = np.pad(e, P).astype(np.float32); q = (ok.shape[0] // k, k, ok.shape[1] // k, k); c = ok.reshape(q).sum((1, 3)); v = c > 0
                m = np.where(ok, e, 0).reshape(q).sum((1, 3), dtype=np.float64); t = np.where(ok, e, -1e9).reshape(q).max((1, 3)); s1 = np.full(c.shape, ND, np.int16); m1 = s1.copy(); s1[v] = np.round(m[v] / c[v] * 10); m1[v] = np.round(t[v] * 10)
                S[y, x] = s1; M[y, x] = m1; C[y, x] = np.minimum(c, 65535); n += int(v.sum()); ant += int(c.sum()); T.append((s1[v].min(), m1[v].max()))
        return S, M, C, {'crs': r.crs.to_wkt() if r.crs else None, 'x0': g.c, 'y0': g.f, 'dx': g.a * k, 'dy': g.e * k, 'native': abs(g.a), 'soundings': ant, 'cells': n, **tall(*[np.array(q) for q in zip(*T)] if T else ([], []))}

def punkter(o, d=None):   # a list of lat, lon, depth (WGS84), into UTM 29 or 30 N
    from pyarrow import csv
    from pyproj import Transformer
    D = []; T = None; n = 0
    for b in csv.open_csv(o, read_options=csv.ReadOptions(block_size=1 << 26, column_names=['a', 'b', 'd'], skip_rows=1), convert_options=csv.ConvertOptions(column_types={c: 'float64' for c in 'abd'})):
        a, l, z = [b.column(i).to_numpy(zero_copy_only=False) for i in range(3)]; v = np.isfinite(a + l + z); a, l, z = a[v], l[v], z[v]; n += len(z)
        if not len(z): continue
        if T is None: ep = 32629 if np.median(l) < -6 else 32630; T = Transformer.from_crs(4326, ep, always_xy=True)
        e, m = T.transform(l, a); D.append(samle([[(np.floor(e / CELL).astype(np.int64) << 32) + np.floor(m / CELL).astype(np.int64), z, z, np.ones(len(z), np.int64)]]))
        if sum(len(q[0]) for q in D[1:]) > max(4e6, len(D[0][0]) / 2): samle(D)
    if not D: return None
    k, s, m, c = samle(D); D.clear(); x, y = k >> 32, k & 0xffffffff; x0, y1 = x.min(), y.max(); h, w = int(y1 - y.min() + 1), int(x.max() - x0 + 1)
    if h * w > 6e8: raise ValueError(f'too wide: {h} x {w} cells')
    S, M = flate(h, w, np.int16, d, ND), flate(h, w, np.int16, d, ND); C = flate(h, w, np.uint16, d); r = (y1 - y) * w + x - x0; del x, y; s, m = np.round(s / c * 10), np.round(m * 10)
    for F, q in (S, s), (M, m), (C, np.minimum(c, 65535)): F.reshape(-1)[r] = q
    return S, M, C, {'crs': f'EPSG:{ep}', 'x0': float(x0 * CELL), 'y0': float((y1 + 1) * CELL), 'dx': CELL, 'dy': -CELL, 'native': None, 'soundings': n, 'cells': len(k), **tall(s, m)}

def krymp(f, ut):   # the survey's grids, or its points when it has none; the MEDIN record comes along
    A, meta = {}, []; z = zipfile.ZipFile(f); N = z.infolist(); B = [i for i in N if i.filename.lower().endswith('.bag')]
    def med(navn, R):
        if R is None: return
        n = len(meta); A.update({f'mean{n}': R[0], f'shoal{n}': R[1], f'n{n}': R[2]}); meta.append({'file': navn.split('/')[-1], **R[3]})
    with tempfile.TemporaryDirectory(dir=os.path.dirname(ut)) as d:
        for i in B: p = z.extract(i, d + '/bag'); med(i.filename, rutenett(p, d)); os.remove(p)
        for i in [] if B else [i for i in N if i.filename.lower().endswith('.csv.zip')]:
            with zipfile.ZipFile(z.open(i)) as y:
                for j in y.infolist():
                    if j.filename.lower().endswith('.csv'): med(j.filename, punkter(y.open(j), d))
        X = [m for m in meta if m['cells']]
        if not X: raise ValueError('no soundings in ' + os.path.basename(f))
        np.savez_compressed(ut + '.del.npz', meta=json.dumps(meta), medin=json.dumps([z.read(i).decode('utf8', 'replace') for i in N if i.filename.lower().endswith('.xml')]), **A); A.clear(); os.replace(ut + '.del.npz', ut)
    return {'cells': sum(m['cells'] for m in X), 'deepest': min(m['deepest'] for m in X), 'shoalest': max(m['shoalest'] for m in X)}

# ---- all of it
def ledig(): return round(next(int(l.split()[1]) for l in open('/proc/meminfo') if l.startswith('MemAvailable')) / 1e6, 1)

def arbeidere(n, minne): return cf.ProcessPoolExecutor(n, mp_context=mp.get_context('spawn'), initializer=grense, initargs=(minne,), max_tasks_per_child=1)   # (a new one for each survey, so none starts with what the last one held)

def hent(kyst, ut, konto, R=None, krymp=krymp):
    R = sorted(R or liste(kyst), key=lambda r: -r['size']); os.makedirs(ut, exist_ok=True); t0 = time.time(); fri = shutil.disk_usage(ut).free; cv = threading.Condition(); bruk = [0]; n = [0, 0]; P = arbeidere(SAMTIDIG, MINNE)
    tak = max(2.3 * R[0]['size'], fri - 9e9); print(round(fri / 1e9), 'GB free, at most', round(tak / 1e9, 1), 'GB in work at once', flush=True)   # the largest first, while the disk is empty
    def en(r):
        z = f'{ut}/{r["id"]}.zip'; v = 2.3 * r['size']
        with cv: cv.wait_for(lambda: bruk[0] + v <= tak); bruk[0] += v
        try:
            for k in range(4):
                try:
                    konto.zip(r['id'], z + '.del'); s = os.path.getsize(z + '.del'); q = zipfile.ZipFile(z + '.del'); assert q.testzip() is None and any(i.filename.lower().endswith(('.bag', '.csv.zip')) for i in q.infolist())
                    if konto.hvem.lower() in b' '.join([q.comment, *[i.filename.encode() for i in q.infolist()], *[q.read(i) for i in q.infolist() if i.filename.lower().endswith('.xml')]]).lower(): return {**r, 'feil': 'names the account'}
                    os.replace(z + '.del', z); break
                except Exception as e: feil = type(e).__name__ + ' ' + str(getattr(getattr(e, 'response', None), 'status_code', '')); time.sleep(5 * (k + 1))
            else: return {**r, 'feil': feil}
            if s > STOR:
                try: r = {**r, 'kind': '10m', 'file': r['id'] + '.npz', **P.submit(krymp, z, z[:-4] + '.npz').result()}
                except MemoryError as e: return {**r, 'feil': f'MemoryError {e}', 'igjen': z}
                except Exception as e: os.remove(z); return {**r, 'feil': f'{type(e).__name__} {e}'}
                os.remove(z)
            else: r = {**r, 'kind': 'original', 'file': r['id'] + '.zip'}
            with cv:
                n[0] += 1; n[1] += s
                if n[0] % 10 == 0 or s > 1e9: print(time.strftime('%T'), n[0], 'of', len(R), round(n[1] / 1e9, 1), 'GB', round(n[1] / 1e6 / (time.time() - t0)), 'MB/s,', ledig(), 'GB of memory free', flush=True)
            return r
        finally:
            with cv: bruk[0] -= v; cv.notify_all()
    with cf.ThreadPoolExecutor(SAMTIDIG) as ex: Q = list(ex.map(en, R))
    P.shutdown()
    for i, r in enumerate(Q):
        if 'igjen' not in r: continue
        z = r.pop('igjen'); print('once more, alone:', r['id'], r['title'], r['feil'], flush=True)
        with arbeidere(1, SAMTIDIG * MINNE) as P:
            try: Q[i] = {**{k: v for k, v in r.items() if k != 'feil'}, 'kind': '10m', 'file': r['id'] + '.npz', **P.submit(krymp, z, z[:-4] + '.npz').result()}
            except Exception as e: r['feil'] = f'{type(e).__name__} {e}'
        os.remove(z)
    F = [r for r in Q if 'feil' in r]
    for r in F: print('MISSING', r['id'], r['title'], r['feil'])
    if F: raise SystemExit(f'{len(F)} of {len(R)} surveys are missing: no release')
    pakk(ut, kyst, Q)

def pakk(ut, kyst, Q):   # tars under GitHub's limit; each file goes from the disk as it is packed
    Q.sort(key=lambda r: r['id']); T = None; s = n = 0
    for r in Q:
        f = f'{ut}/{r["file"]}'; b = r['bytes'] = os.path.getsize(f)
        if T is None or s + b > TAR:
            if T: T.close()
            n += 1; s = 0; T = tarfile.open(f'{ut}/ukdybde-{n}.tar', 'w')
        i = tarfile.TarInfo(r['file']); i.size = b; r['tar'] = n
        with open(f, 'rb') as o: T.addfile(i, o)
        s += b + 1024; os.remove(f)
    T.close(); K = {k: sum(r['kind'] == k for r in Q) for k in ('original', '10m')}
    json.dump({'coast': kyst, 'fetched': time.strftime('%Y-%m-%d'), 'source': 'UKHO Seabed Mapping Service', 'licence': 'UKHO Bathymetry Data Licence v1.0', 'attribution': 'Contains United Kingdom Hydrographic Office data © Crown copyright and database right.', 'surveys': Q}, open(ut + '/ukdybde.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    open(ut + '/notat.md', 'w', encoding='utf-8').write(f"""Britiske sjømålinger for kysten «{kyst}»: {len(Q)} målinger fra UK Hydrographic Offices Seabed Mapping Service, hentet {time.strftime('%Y-%m-%d')} av `tools/verden/ukdybde.py`.

**Contains United Kingdom Hydrographic Office data © Crown copyright and database right.** Lisens: [UKHO Bathymetry Data Licence v1.0]({SITE}/assets/TERMS%20OF%20USE%20Seabed%20Mapping%20Data.pdf).

**Not to be used for navigation.** Dette er ikke et sjøkart, og UKHO står ikke bak spillet eller denne samlingen.

- `ukdybde.json`: alle målingene, med tittel, år, oppløsning og hvilken fil de ligger i.
- `ukdybde-<n>.tar`: én fil per måling. {K['original']} er `<id>.zip`, uendret slik UKHO ga dem. {K['10m']} over 30 MB er `<id>.npz`, bearbeidet av oss til ruter på 10 m: `mean` (snittdybden), `shoal` (den grunneste) og `n` (antall punkter), i desimeter, negativt under vann, {ND} er tomt. En måling kan være spredt over 1 500 millioner ruter (9 GB): pakk ut `.npy`-fila av `.npz` og les den med `np.load(…, mmap_mode='r')`. Noen målinger er gjort fra fly og har også land.
""")
    print(f'{len(Q)} surveys, {K["original"]} as they came and {K["10m"]} in 10 m cells, {n} tars, {round(sum(r["bytes"] for r in Q) / 1e9, 2)} GB')

# ---- the checks
bad = 0
def sjekk(ok, hva, v=''):
    global bad; bad += not ok; print('OK  ' if ok else 'FEIL', hva, v)

def trang(f, ut):   # (for the checks: a survey that needs more than one worker may hold)
    if resource.getrlimit(resource.RLIMIT_DATA)[0] <= MINNE and 'large-csv' in f: raise MemoryError('too much for one of three')
    return krymp(f, ut)

def prove():
    import rasterio
    from pyproj import Transformer
    global STOR, TAR
    rng = np.random.default_rng(3)
    with tempfile.TemporaryDirectory() as tmp:
        # a grid of 2 m, 23 x 34 cells (so the last 10 m cells are cut), a rock in one cell and a corner without soundings
        e = (-30 + rng.normal(0, .5, (23, 34))).astype(np.float32); e[7, 13] = -2.4; e[:5, :10] = 1e6; b = os.path.join(tmp, 'a.bag')
        with rasterio.open(b, 'w', driver='BAG', width=34, height=23, count=2, dtype='float32', crs='EPSG:32630', transform=rasterio.transform.from_origin(500000, 6700000, 2, 2), nodata=1e6) as r: r.write(e, 1); r.write(np.ones_like(e), 2)
        S, M, C, m = rutenett(b); sjekk(S.shape == (5, 7) and (m['x0'], m['y0'], m['dx'], m['dy']) == (500000, 6700000, 10, -10), 'the grid becomes 10 m cells in its own frame', (S.shape, m['x0'], m['y0'], m['dx']))
        sjekk(M[1, 2] == -24 and S[1, 2] < -280, 'a rock in one 2 m cell is kept as the shoalest', (int(M[1, 2]), int(S[1, 2]))); sjekk(S[0, 0] == ND and C[0, 0] == 0 and C[4, 6] == 12 and m['soundings'] == 23 * 34 - 50, 'cells without soundings are empty, and every sounding is counted', m['soundings'])
        sjekk(abs(S[2, 3] / 10 - e[10:15, 15:20].mean()) <= .051, 'the mean is the mean')
        # points as the service writes them, against a count cell by cell
        n = 4000; x, y, d = 500000 + rng.uniform(0, 90, n), 6700000 + rng.uniform(0, 60, n), -rng.uniform(5, 60, n).round(1); lo, la = Transformer.from_crs(32630, 4326, always_xy=True).transform(x, y)
        t = 'Lat (DD),Long (DD),Depth\r\n' + ''.join(f'{a:013.9f},{"-" if o < 0 else ""}{abs(o):013.9f},{q:.3f}\r\n' for a, o, q in zip(la, lo, d)); S, M, C, m = punkter(io.BytesIO(t.encode())); T = {}
        for a, o, q in zip(x, y, d): T.setdefault((int((m['y0'] - o) // 10), int((a - m['x0']) // 10)), []).append(q)
        sjekk(C.sum() == n and len(T) == (C > 0).sum() and all(C[k] == len(v) and M[k] == round(max(v) * 10) and abs(S[k] / 10 - np.mean(v)) <= .051 for k, v in T.items()), 'points become the same cells as counted one by one', len(T))
        # a survey of two small areas far apart, 14 000 x 14 000 cells (the real ones go to 60 000 x 25 000): shrunk by a worker that may hold 1 GB
        b2 = os.path.join(tmp, 'b.bag'); n2 = 14000
        with rasterio.open(b2, 'w', driver='GTiff', width=n2, height=n2, count=1, dtype='float32', crs='EPSG:32630', transform=rasterio.transform.from_origin(300000, 6700000, 10, 10), nodata=1e6, tiled=True, blockxsize=512, blockysize=512, compress='deflate', SPARSE_OK=True) as r:
            for q in (0, n2 - 512): r.write(np.full((1, 512, 512), -20 - q / 1000, np.float32), window=rasterio.windows.Window(q, q, 512, 512))
        with zipfile.ZipFile(tmp + '/vid.zip', 'w', zipfile.ZIP_DEFLATED) as z: z.write(b2, 'x/b.bag')
        with cf.ProcessPoolExecutor(1, mp_context=mp.get_context('spawn'), initializer=grense, initargs=(1e9,)) as P:
            try: q = P.submit(krymp, tmp + '/vid.zip', tmp + '/vid.npz').result()
            except Exception as e: q = type(e).__name__
        sjekk(q == {'cells': 2 * 512 * 512, 'deepest': -33.5, 'shoalest': -20.0} and not [f for f in os.listdir(tmp) if f.endswith('.del.npz')], 'a survey spread wide is shrunk without holding all of it in memory', q)
        # the whole way with an account that only copies: two small, two large, and the packing
        K = os.path.join(tmp, 'k'); os.makedirs(K); STOR = 5e4
        def pakke(i, navn, data, vekt=0):
            with zipfile.ZipFile(f'{K}/{i}', 'w') as z: z.writestr('Terms of Use.pdf', b'%PDF' + rng.bytes(vekt)); z.writestr(f'x/{navn}', data); z.writestr('x/a-MEDIN.xml', '<title>Sullom Voe</title>')
        c = io.BytesIO()
        with zipfile.ZipFile(c, 'w', zipfile.ZIP_DEFLATED) as z: z.writestr('a.csv', t)
        for i, w in (('small', 0), ('large', 90000)): pakke(i + '-csv', 'a.csv.zip', c.getvalue(), w - 60000 if w else 0); pakke(i + '-bag', 'a.bag', open(b, 'rb').read(), w)
        STOR = max(os.path.getsize(f'{K}/small-{q}') for q in ('csv', 'bag')) + 1; TAR = 1.2 * STOR
        class Kopi:
            hvem = b'skipper@example.org'
            def zip(s, i, f): shutil.copy(f'{K}/{i}', f)
        R = [{'id': i, 'title': i, 'size': os.path.getsize(f'{K}/{i}')} for i in sorted(os.listdir(K))]; ut = os.path.join(tmp, 'ut'); hent('x', ut, Kopi(), R); J = json.load(open(ut + '/ukdybde.json', encoding='utf-8')); G = {}
        for f in sorted(os.listdir(ut)):
            if f.endswith('.tar'):
                with tarfile.open(f'{ut}/{f}') as q: G.update({i.name: (int(f[8:-4]), q.extractfile(i).read()) for i in q})
        L = {r['id']: r for r in J['surveys']}; sjekk(sorted(os.listdir(ut)) == sorted({f'ukdybde-{a}.tar' for a, _ in G.values()} | {'ukdybde.json', 'notat.md'}) and 'Crown copyright' in open(ut + '/notat.md', encoding='utf-8').read(), 'only the tars, the list and the note with the source are left', len(os.listdir(ut)))
        sjekk({r['file']: (r['tar'], r['bytes']) for r in L.values()} == {k: (a, len(v)) for k, (a, v) in G.items()}, 'the list says where each file is and how large'); sjekk(G['small-bag.zip'][1] == open(f'{K}/small-bag', 'rb').read(), 'a small survey is kept to the byte')
        Z = np.load(io.BytesIO(G['large-bag.npz'][1])); sjekk(L['large-bag']['kind'] == '10m' and Z['shoal0'][1, 2] == -24 and 'Sullom' in str(Z['medin']) and L['large-bag']['shoalest'] == -2.4, 'a large one is shrunk, with its record', L['large-bag']['shoalest'])
        def stopper(k, R):
            try: hent('x', os.path.join(tmp, 'ut2'), k, R); return 'went through'
            except SystemExit as e: return str(e)
        time.sleep = lambda s: None; r = stopper(Kopi(), R + [{'id': 'gone', 'title': 'gone', 'size': 1}]); sjekk('1 of 5' in r and not [f for f in os.listdir(tmp + '/ut2') if f.endswith('.tar')], 'one survey that does not come stops the release', r)
        hent('x', os.path.join(tmp, 'ut3'), Kopi(), R, trang); L3 = {r['id']: r for r in json.load(open(tmp + '/ut3/ukdybde.json', encoding='utf-8'))['surveys']}
        sjekk(L3 == L and sorted(os.listdir(tmp + '/ut3')) == sorted(os.listdir(ut)), 'a survey that needs more memory than one worker may hold is shrunk alone afterwards', {k: v['kind'] for k, v in L3.items()})
        class Navn(Kopi): hvem = b'sullom'
        r = stopper(Navn(), R); sjekk('4 of 4' in r, 'a file that names the account stops it', r)
    return 1 if bad else 0

if __name__ == '__main__':
    hva, *a = sys.argv[1:] or ['']
    if hva == 'prove': sys.exit(prove())
    elif hva == 'liste': liste(a[0])
    elif hva == 'hent':
        if not (os.environ.get('UKHO_USER') and os.environ.get('UKHO_PASSWORD')): sys.exit('UKHO_USER and UKHO_PASSWORD are not set (GitHub: Settings, Secrets and variables, Actions). Put them in and run the job again')
        R = liste(a[0]); hent(a[0], a[1], Konto(os.environ.pop('UKHO_USER').strip(), os.environ.pop('UKHO_PASSWORD')), R)
    else: sys.exit(__doc__ or 'liste | hent | prove')
