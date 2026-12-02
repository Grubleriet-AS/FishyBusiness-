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

# one chunk (UTM 33, e0..e1 x n0..n1) at the cell asked, as float32 rows north first
def chunk(wcs, cov, D, e0, n0, e1, n1, cell, verbose):
    import tifffile, io, numpy as np
    a, b = D['axes'][:2]; crs = 'http://www.opengis.net/def/crs/EPSG/0/25833'; w = int(round((e1 - e0) / cell)); h = int(round((n1 - n0) / cell))
    q = [('service', 'WCS'), ('version', '2.0.1'), ('request', 'GetCoverage'), ('coverageId', cov), ('format', 'image/tiff'),
         ('subset', f'{a}({e0},{e1})'), ('subset', f'{b}({n0},{n1})'), ('scaleSize', f'{a}({w}),{b}({h})')]
    if '25833' not in D['srs']: q += [('subsettingCrs', crs), ('outputCrs', crs)]
    r = get(wcs, params=q)
    if verbose: print('  get', r.status_code, r.headers.get('content-type'), len(r.content), r.url[:300], flush=True)
    if not r.ok or (b'II*' not in r.content[:4] and b'MM\x00*' not in r.content[:4]):
        print('  not a tiff', e0, n0, r.status_code, r.content[:500], flush=True); return None
    with tifffile.TiffFile(io.BytesIO(r.content)) as T:
        pg = T.pages[0]; A = pg.asarray().astype(np.float32); nod = pg.tags.get(42113); nod = float(nod.value) if nod is not None else None
    if A.ndim == 3: A = A[..., 0]
    if nod is not None: A[A == nod] = np.nan
    A[(A < -500) | (A > 3000)] = np.nan
    if A.shape != (h, w): print('  shape', A.shape, 'asked', (h, w), flush=True)
    return A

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

if __name__ == '__main__':
    if sys.argv[1] == 'probe': probe()
    elif sys.argv[1] == 'fetch': fetch(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'out', 'dtm'))
