# Beviset for at vårt eget lager holder (VK1): bygger det flisene leser fra Overture to ganger, én gang fra Overture og én gang fra
# lageret (tools/map/ovarkiv.py) med Overture stengt, og sammenligner hver del byte for byte.
#   KYST_KYST=skottland [KYST_ARKIV=<mappa>] python3 tools/verden/prov_arkiv.py -10,24 ...   (uten mappa: utgivelsen i kyster.json)
#   ... --rodt   tar bort hver tusende bygning og vei fra lageret først: da skal prøven bli rød
import sys, os, json, hashlib, time, multiprocessing as mp
HER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HER, '..', 'map'))
import numpy as np
RED = '--rodt' in sys.argv

# det marka, navnene og stedene leser (coast.cover_tile og chart.names spør om Norges landmaske, og den gjelder ikke her): radene slik de kommer
def dekke(ov, box):
    h = hashlib.sha256()
    for typ, c in (('base/land_cover', ['geometry', 'subtype', 'cartography']), ('base/land', ['geometry', 'subtype', 'class']), ('base/land_use', ['geometry', 'subtype', 'class']),
                   ('base/land', ['geometry', 'subtype', 'class', 'names']), ('base/water', ['geometry', 'subtype', 'class', 'names']), ('base/infrastructure', ['class', 'names']), ('transportation/segment', ['class', 'names']),
                   ('divisions/division', ['geometry', 'subtype', 'class', 'names', 'population']), ('places/place', ['geometry', 'taxonomy', 'operating_status', 'confidence'])):
        t = ov.features(typ, box, c)
        for r in (t.select(c).to_pylist() if t is not None else []): h.update(repr(r).encode())
    return h.digest()

def bygg(a):
    t, kilde = a; import ov, ovarkiv, frame
    os.environ['KYST_OV'] = ov.RELEASE if kilde == 'overture' else ''
    if not os.environ['KYST_OV']: del os.environ['KYST_OV']; ov.COASTS[ov.COAST]['arkiv'] = ov.COASTS[ov.COAST].get('arkiv') or 'prove'   # 'prove': the archive in KYST_ARKIV, before it is a release
    if kilde == 'lager':
        def stengt(*a, **k): raise RuntimeError('Overture ble spurt, enda bygget skulle lese lageret')
        ov.S.get = stengt
        if RED:
            org = ovarkiv.features
            def hull(typ, box, cols): r = org(typ, box, cols); return r if r is None or typ not in ('buildings/building', 'transportation/segment') else r.filter(np.arange(r.num_rows) % 1000 != 7)
            ovarkiv.features = hull
    import coast, vectors, water, shore, chart; from region import fill, polys_of; from scipy import ndimage
    tx, ty = t; R = frame.Region('p', tx * 5, ty * 5, tx * 5 + 5, ty * 5 + 5); box = R.lonlat_box(1); ix, iy, nx, ny = R.grid(0.025); fx, fy, fnx, fny = R.grid(0.05)
    M = fill(polys_of(ov.features('base/land', box, ['geometry', 'subtype']), lambda s: s == 'land'), 0.025, ix, iy, nx, ny); bw = coast.breakwaters(box)
    if bw: M = np.maximum(M, fill(bw, 0.025, ix, iy, nx, ny))
    lc = ov.features('base/land_cover', box, ['geometry', 'subtype']); L = {'mask': M, 'depth': np.where(M.reshape(1000, 2, 1000, 2).max(axis=(1, 3)) > 0, 0, 20).astype(np.int16)}
    d = ndimage.distance_transform_edt(M > 0) * 25; near = lambda x, y: d[min(1999, max(0, int(y // 25))), min(1999, max(0, int(x // 25)))] <= 2000
    out = {'mask': M.tobytes(), 'forest': (fill(polys_of(lc, lambda s: s == 'forest'), 0.05, fx, fy, fnx, fny) if lc is not None else M[:1]).tobytes(), 'rader': dekke(ov, box)}
    n = {}
    for k, (b, c) in vectors.build(tx, ty, near, L).items(): out[k] = b; n[k] = c
    out['water'], n['water'] = water.build(tx, ty, {**L, 'hgt': np.zeros((ny, nx), np.int16)}); out['shore'], n['shore'] = shore.build(tx, ty, L); out['coast1'], n['coast1'] = chart.coast1(tx, ty); out['coast2'], n['coast2'] = chart.coast2(tx, ty); n['land'] = round(float(M.mean()), 3)
    return t, kilde, {k: hashlib.sha256(bytes(b)).hexdigest()[:12] for k, b in out.items()}, n

if __name__ == '__main__':
    T = [tuple(map(int, a.split(','))) for a in sys.argv[1:] if a != '--rodt']; t0 = time.time()
    with mp.Pool(4, maxtasksperchild=1) as p: R = p.map(bygg, [(t, k) for t in T for k in ('overture', 'lager')], chunksize=1)
    G = {(t, k): (h, n) for t, k, h, n in R}; bad = 0
    for t in T:
        a, b = G[(t, 'overture')], G[(t, 'lager')]; d = [k for k in a[0] if a[0][k] != b[0][k]]; bad += len(d); print('OK  ' if not d else 'ULIK', t, len(a[0]), 'deler', d, a[1])
    print(round(time.time() - t0), 's'); sys.exit(1 if bad else 0)
