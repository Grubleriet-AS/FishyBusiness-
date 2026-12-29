# Hvor finnes det åpne britiske sjømålinger (UKHO, Seabed Mapping Service) langs den skotske kysten, og hvor er hullene?
# Leser registeret over målingene (flate, år, oppløsning; ikke selve dybdene) og landet fra lageret vårt (tools/map/ovarkiv.py).
#   KYST_KYST=skottland [KYST_ARKIV=<mappa>] python3 tools/verden/ukho.py
import sys, os, json, urllib.request, numpy as np
from scipy import ndimage
HER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HER, '..', 'map'))
import ov, frame
from region import fill, polys_of
from shapely.geometry import shape
URL = 'https://seabedmappingservice-live.azurewebsites.net/api/featuremetadata'; C = 0.1   # celler på 100 m
def main():
    f = os.path.join(HER, 'cache', 'ukho.json'); os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f): urllib.request.urlretrieve(URL, f)
    M = json.load(open(f))['data']['metadataDataset']; T = [tuple(t) for t in ov.COASTS[ov.COAST]['fliser']]
    X0, Y0 = min(t[0] for t in T) * 50, min(t[1] for t in T) * 50; nx, ny = [round((max(t[k] for t in T) * 50 + 50 - v) / C) for k, v in ((0, X0), (1, Y0))]; ix, iy = round(X0 / C), round(Y0 / C)
    # Skottlands eget land (divisions, GB-SCT) og alt land (så Nord-Irland og England ikke er hav)
    alt = fill(polys_of(ov.features('base/land', tuple(ov.COASTS[ov.COAST]['boks']), ['geometry', 'subtype']), lambda s: s == 'land'), C, ix, iy, nx, ny) > 0
    paa = np.zeros((ny, nx), bool)
    for a, b in T: paa[round((b * 50 - Y0) / C):round((b * 50 + 50 - Y0) / C), round((a * 50 - X0) / C):round((a * 50 + 50 - X0) / C)] = True
    G = {'alle': [], 'rutenett på 10 m eller finere': []}; yr = []
    for m in M:
        try: g = shape(m['derivedSpatialExtent'])
        except Exception: continue
        if not g.is_valid: g = g.buffer(0)
        b = g.bounds
        if not b or b[3] < 54.4 or b[0] > 1 or b[2] < -11: continue
        P = [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon']; G['alle'] += P; r = [q['spatialResolution'] for q in m.get('datasetSpatialResolutions') or [] if q['spatialResolutionType']['id'] == 1]
        if r and min(r) <= 10: G['rutenett på 10 m eller finere'] += P
    d = ndimage.distance_transform_edt(~alt) * C; lat = frame.to_ll(np.full(ny, X0 + nx * C / 2), Y0 + (np.arange(ny) + .5) * C)[1]; lon = frame.to_ll(X0 + (np.arange(nx) + .5) * C, np.full(nx, Y0 + ny * C / 2))[0]
    LA = np.broadcast_to(lat[:, None], (ny, nx)); omr = {'hele': np.ones((ny, nx), bool)}
    X, Y = np.meshgrid(X0 + (np.arange(0, nx, 10) + 5) * C, Y0 + (np.arange(0, ny, 10) + 5) * C); lo, la = frame.to_ll(X.ravel(), Y.ravel()); k = np.ones((10, 10)); lo, la = [np.kron(v.reshape(X.shape), k)[:ny, :nx] for v in (lo, la)]
    omr |= {'Shetland': (la > 59.7) & (lo > -2.6), 'Orknøyene': (la > 58.7) & (la <= 59.6) & (lo > -3.6), 'østkysten (Wick til Eyemouth)': (la > 55.7) & (la <= 58.66) & (lo > -4.4) & (lo < -1), 'nordvest (Cape Wrath til Skye)': (la > 57) & (la < 58.8) & (lo <= -4.7) & (lo > -6.6), 'Hebridene ytre': (la > 56.7) & (lo <= -6.9), 'sørvest (Mull til Solway)': (la > 54.5) & (la <= 56.7) & (lo <= -4) & (lo > -7)}
    for n, P in G.items():
        A = fill(P, C, ix, iy, nx, ny) > 0; print(f'\n{n}: {len(P)} flater. Andel av sjøen som er målt:')
        for o, q in omr.items(): print(f'  {o:34}', '  '.join(f'{a}-{b} km fra land {100 * A[(d > a) & (d <= b) & paa & q].mean():3.0f} %' for a, b in ((0, 1), (1, 5), (5, 20))))
if __name__ == '__main__': main()
