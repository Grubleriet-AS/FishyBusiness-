# Kartverket's terrain model at 10 m (or finer) for the detail of the ground in 3D (Jonas 02.12.2026: «Prøv detaljkartet fra DTM10
# likevel»; 3d-verden.md 4.11b2). The game's heights are Copernicus GLO-30 on 25 m cells; the real ridges, gullies and crags are
# smaller than that. Geonorge is closed to the cloud session, so .github/workflows/dtm.yml runs this; a session bakes the result.
#   python3 tools/map/dtm.py probe          what Geonorge's catalogue lists as WCS for the terrain models, and their coverages
#   python3 tools/map/dtm.py fetch [out]    each area of dtm.json as heights in decimetres (int16) on its cell, UTM 33, north first
import os, re, sys, json, time, requests
HERE = os.path.dirname(os.path.abspath(__file__))
S = requests.Session(); S.headers['User-Agent'] = 'kystfiske-dtm/1 (github.com/Grubleriet-AS/FishyBusiness-)'
CFG = json.load(open(os.path.join(HERE, 'dtm.json')))

def get(url, **kw):
    for k in range(4):
        try: return S.get(url, timeout=(20, 240), **kw)
        except Exception:
            if k == 3: raise
            time.sleep(5 * (k + 1))

def probe():
    urls = set(CFG.get('candidates', []))
    for q in ('digital terrengmodell 10', 'DTM 10', 'nasjonal høydemodell', 'høydemodell DTM'):
        try:
            r = get('https://kartkatalog.geonorge.no/api/search', params={'text': q, 'limit': 50}); print('catalogue', q, r.status_code, flush=True)
            for res in r.json().get('Results', []):
                t = res.get('Title', '')
                if not re.search(r'terreng|høyde|hoyde|dtm|dem', t, re.I): continue
                print('  ', t, '|', res.get('DistributionProtocol'), '|', res.get('DistributionUrl') or res.get('GetCapabilitiesUrl'), '|', (res.get('LegendDescriptionUrl') or ''), flush=True)
                for k in ('DistributionUrl', 'GetCapabilitiesUrl', 'ServiceUrl', 'ServiceDistributionUrlForDataset'):
                    v = res.get(k)
                    if v and 'http' in str(v) and re.search(r'wcs|wms', str(v), re.I): urls.add(str(v).split('?')[0])
        except Exception as e: print('catalogue failed', q, repr(e)[:200], flush=True)
    for u in sorted(urls):
        try:
            r = get(u, params={'service': 'WCS', 'request': 'GetCapabilities'}); body = r.text
            ids = sorted({a or b for a, b in re.findall(r'<(?:wcs:)?CoverageId>([^<]+)<|<(?:wcs:)?Identifier>([^<]+)<', body)})[:60]
            print('caps WCS', u, r.status_code, len(body), ids, flush=True)
            m = re.search(r'<(?:ows:)?AccessConstraints>([^<]*)<|<(?:ows:)?Fees>([^<]*)<', body)
            if m: print('  constraints', m.group(0)[:300], flush=True)
        except Exception as e: print('caps failed', u, repr(e)[:200], flush=True)

def describe(wcs, cov):
    r = get(wcs, params={'service': 'WCS', 'version': '2.0.1', 'request': 'DescribeCoverage', 'coverageId': cov})
    t = r.text; print('describe', r.status_code, len(t), flush=True); print(t[:2500], flush=True)
    ax = re.search(r'axisLabels="([^"]+)"', t); srs = re.search(r'srsName="([^"]+)"', t)
    return {'axes': ax.group(1).split() if ax else ['x', 'y'], 'srs': srs.group(1) if srs else ''}

# one chunk (UTM 33, e0..e1 x n0..n1) at the cell asked, as float32 rows north first. Geonorge's height services are ArcGIS: their
# WCS 2.0 refused scaleSize (400, 02.12.2026), so the forms are tried in turn and the first that gives a GeoTIFF is kept (FORM)
FORM = [None]
def chunk(wcs, cov, D, e0, n0, e1, n1, cell, verbose):
    import tifffile, io, numpy as np
    a, b = D['axes'][:2]; w = int(round((e1 - e0) / cell)); h = int(round((n1 - n0) / cell))
    forms = [
        ('wcs1', [('service', 'WCS'), ('version', '1.0.0'), ('request', 'GetCoverage'), ('coverage', cov), ('crs', 'EPSG:25833'), ('bbox', f'{e0},{n0},{e1},{n1}'), ('width', str(w)), ('height', str(h)), ('format', 'GeoTIFF')]),
        ('wcs1n', [('service', 'WCS'), ('version', '1.0.0'), ('request', 'GetCoverage'), ('coverage', '1'), ('crs', 'EPSG:25833'), ('bbox', f'{e0},{n0},{e1},{n1}'), ('width', str(w)), ('height', str(h)), ('format', 'GeoTIFF')]),
        ('wcs2s', [('service', 'WCS'), ('version', '2.0.1'), ('request', 'GetCoverage'), ('coverageId', cov), ('format', 'image/tiff'), ('subset', f'{a}({e0},{e1})'), ('subset', f'{b}({n0},{n1})'), ('scalesize', f'{a}({w}),{b}({h})')]),
        ('wcs2f', [('service', 'WCS'), ('version', '2.0.1'), ('request', 'GetCoverage'), ('coverageId', cov), ('format', 'image/tiff'), ('subset', f'{a}({e0},{e1})'), ('subset', f'{b}({n0},{n1})'), ('scaleFactor', str(1.0 / cell))]),
    ]
    if FORM[0]: forms = [f for f in forms if f[0] == FORM[0]]
    for name, q in forms:
        r = get(wcs, params=q)
        ok = r.ok and (r.content[:4] in (b'II*\x00', b'MM\x00*'))
        if verbose or not ok: print('  get', name, r.status_code, r.headers.get('content-type'), len(r.content), r.url[:260], flush=True)
        if not ok:
            if verbose or not FORM[0]: print('   ', re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', r.text[:3000]))[-500:], flush=True)
            continue
        FORM[0] = name
        with tifffile.TiffFile(io.BytesIO(r.content)) as T:
            pg = T.pages[0]; A = pg.asarray().astype(np.float32); nod = pg.tags.get(42113); nod = float(nod.value) if nod is not None else None
        if A.ndim == 3: A = A[..., 0]
        if nod is not None: A[A == nod] = np.nan
        A[(A < -500) | (A > 3000)] = np.nan
        if A.shape != (h, w): print('  shape', A.shape, 'asked', (h, w), flush=True)
        return A
    return None

def fetch(out):
    import numpy as np
    from pyproj import Transformer
    os.makedirs(out, exist_ok=True); wcs, cov, cell, step = CFG['wcs'], CFG['coverage'], CFG.get('cell', 10), CFG.get('chunk', 5000)
    D = describe(wcs, cov); print('coverage', D, flush=True)
    try:   # the service's own terms (the licence is checked against them, CLAUDE.md: sources)
        c = get(wcs, params={'service': 'WCS', 'request': 'GetCapabilities'}).text; m = re.search(r'<ows:ServiceIdentification>.*?</ows:ServiceIdentification>', c, re.S)
        print('terms', (m.group(0) if m else c[:1500])[:2500], flush=True)
    except Exception as e: print('terms failed', repr(e)[:200], flush=True)
    tr = Transformer.from_crs('EPSG:4326', 'EPSG:25833', always_xy=True)
    man = {'source': 'Kartverket, ' + CFG.get('title', cov) + ' (' + CFG.get('licence', 'CC BY 4.0') + '), ' + wcs + ' ' + cov, 'cell': cell, 'unit': 'dm', 'nodata': -32768, 'areas': {}}
    for ar in CFG['areas']:
        E, N = tr.transform(ar['lon'], ar['lat']); hf = ar['half']
        e0 = int(E - hf) // step * step; n0 = int(N - hf) // step * step; e1 = int(E + hf + step - 1) // step * step; n1 = int(N + hf + step - 1) // step * step
        W = (e1 - e0) // cell; Hh = (n1 - n0) // cell; Z = np.full((Hh, W), np.nan, np.float32); k = 0; t0 = time.time()
        for nn in range(n1, n0, -step):
            for ee in range(e0, e1, step):
                A = chunk(wcs, cov, D, ee, nn - step, ee + step, nn, cell, k < 2); k += 1
                if A is None: continue
                r0 = (n1 - nn) // cell; c0 = (ee - e0) // cell; Z[r0:r0 + A.shape[0], c0:c0 + A.shape[1]] = A[:Hh - r0, :W - c0]
        ok = np.isfinite(Z); Q = np.where(ok, np.clip(np.round(Z * 10), -32000, 32000), -32768).astype(np.int16)
        np.savez_compressed(os.path.join(out, ar['name'] + '.npz'), z=Q, e0=e0, n1=n1, cell=cell)
        man['areas'][ar['name']] = {'e0': e0, 'n1': n1, 'w': int(W), 'h': int(Hh), 'ok': round(float(ok.mean()), 4),
                                    'lo': round(float(np.nanmin(Z)), 1) if ok.any() else None, 'hi': round(float(np.nanmax(Z)), 1) if ok.any() else None}
        print(ar['name'], man['areas'][ar['name']], f'{time.time() - t0:.0f}s', flush=True)
    json.dump(man, open(os.path.join(out, 'manifest.json'), 'w'), indent=0); print('done', flush=True)

# The bake (in the session, from a release): a square of SIDE m round an area's centre, 10 m texels (2048 x 2048, a power of two for
# the mipmaps), RGBA8 rows north first: the surface normal's x (east) and z (south) as 0..255, the share of the sky a texel sees
# (8 directions, 10-300 m), and the curvature (convex 128-255, concave 0-127) at about 20 m. File: b'DTM1', int32 x0, z0 (the game's
# world metres: x = E + 250 km, z = 8050 km - N), int32 size, int32 side (m), then the texels. Sea and missing cells are flat.
SIDE, TEX = 20480, 2048
def blur(A, s):
    import numpy as np
    r = max(1, int(3 * s)); k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum()
    P = np.pad(A, r, mode='edge'); B = sum(k[i] * P[:, i:i + A.shape[1] + 0] for i in range(2 * r + 1))[r:-r] if False else None
    B = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 1, np.pad(A, ((0, 0), (r, r)), mode='edge'))
    return np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 0, np.pad(B, ((r, r), (0, 0)), mode='edge'))
def bake(src, name, out):
    import numpy as np
    from PIL import Image
    D = np.load(os.path.join(src, name + '.npz')); Z = D['z'].astype(np.float32); cell = int(D['cell']); e0 = int(D['e0']); n1 = int(D['n1'])
    Z[Z == -32768] = np.nan; Z /= 10.0; Z = np.where(np.isfinite(Z), np.maximum(Z, 0.0), 0.0)
    ar = [a for a in CFG['areas'] if a['name'] == name][0]
    from pyproj import Transformer
    E, N = Transformer.from_crs('EPSG:4326', 'EPSG:25833', always_xy=True).transform(ar['lon'], ar['lat'])
    ce = int(round((E - SIDE / 2) / 10)) * 10; cn = int(round((N + SIDE / 2) / 10)) * 10   # the square's west and north edges
    c0 = (ce - e0) // cell; r0 = (n1 - cn) // cell; k = SIDE // cell
    sq = Z[r0:r0 + k, c0:c0 + k]; assert sq.shape == (k, k), (sq.shape, k)
    f = 10 // cell; H = sq.reshape(TEX, f, TEX, f).mean(axis=(1, 3)) if f > 1 else sq   # 10 m, averaged
    Hs = blur(H, 0.7); g = 10.0
    dE = np.zeros_like(Hs); dN = np.zeros_like(Hs); dE[:, 1:-1] = (Hs[:, 2:] - Hs[:, :-2]) / (2 * g); dN[1:-1, :] = (Hs[:-2, :] - Hs[2:, :]) / (2 * g)
    nx, nz, ny = -dE, dN, np.ones_like(Hs); L = np.sqrt(nx * nx + ny * ny + nz * nz); nx /= L; nz /= L
    occ = np.zeros_like(H)
    for a in range(8):
        dx, dy = np.cos(a * np.pi / 4), np.sin(a * np.pi / 4); best = np.zeros_like(H)
        for r in (1, 2, 4, 8, 16, 30):
            ox, oy = int(round(dx * r)), int(round(dy * r)); S = np.roll(np.roll(H, -oy, 0), -ox, 1)
            best = np.maximum(best, (S - H) / (10.0 * np.hypot(ox, oy)))
        occ += best / np.sqrt(1 + best * best)
    ao = 1 - occ / 8
    B = blur(H, 2.0); cv = (np.roll(B, 1, 0) + np.roll(B, -1, 0) + np.roll(B, 1, 1) + np.roll(B, -1, 1) - 4 * B) / 100.0   # 1/m
    cvb = np.clip(-cv * 400.0, -1, 1)   # convex (a ridge) > 0
    sea = H <= 0.05
    R = np.clip(nx * 127.5 + 127.5, 0, 255); G = np.clip(nz * 127.5 + 127.5, 0, 255); Bc = np.clip(ao * 255, 0, 255); A = np.clip(cvb * 127.5 + 127.5, 0, 255)
    R[sea] = 127.5; G[sea] = 127.5; Bc[sea] = 255; A[sea] = 127.5
    T = np.stack([R, G, Bc, A], -1).round().astype(np.uint8)
    x0 = ce + 250000; z0 = 8050000 - cn
    with open(out, 'wb') as o: o.write(b'DTM1' + np.array([x0, z0, TEX, SIDE], np.int32).tobytes() + T.tobytes())
    Image.fromarray(T[..., :3]).save(out + '.png'); Image.fromarray(T[..., 3]).save(out + '.cv.png')
    print('baked', name, {'x0': x0, 'z0': z0, 'tex': TEX, 'side': SIDE, 'ao': [round(float(ao.min()), 2), round(float(ao.mean()), 2)], 'sea': round(float(sea.mean()), 3)}, flush=True)

if __name__ == '__main__':
    if sys.argv[1] == 'bake': bake(sys.argv[2], sys.argv[3], sys.argv[4]); sys.exit()
    if sys.argv[1] == 'probe': probe()
    elif sys.argv[1] == 'fetch': fetch(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'out', 'dtm'))
