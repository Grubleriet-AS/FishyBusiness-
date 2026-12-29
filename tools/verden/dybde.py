# How wrong the open depth grids are close to land, measured where we know the answer: Kartverket's 50 m grid (our release dybde-2) at nine
# places in Norway against GEBCO 2025 (450 m, the world) and EMODnet (115 m, Europe).
#   KYST_DYBDE=<the folder depth/ of the release, <tx>_<ty>.npz> python3 tools/verden/dybde.py    (under a minute)
# The release's files hold decimetres, negative under the sea and -32768 where nothing is measured.
import io, os, concurrent.futures as cf, numpy as np, requests, rasterio
from rasterio.windows import from_bounds
from pyproj import Transformer
from scipy.ndimage import map_coordinates, distance_transform_edt
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_TIMEOUT='40')
if os.environ.get('SSL_CERT_FILE'): os.environ.setdefault('CURL_CA_BUNDLE', os.environ['SSL_CERT_FILE'])
W = {'Senja': (17.7, 69.4), 'Lofoten': (14.3, 68.2), 'Helgeland': (12.6, 66.0), 'Frøya': (8.8, 63.75), 'Ålesund': (6.1, 62.5), 'Bergen': (5.1, 60.4), 'Stavanger': (5.7, 59.0), 'Kragerø': (9.5, 58.85), 'Varanger': (30.0, 70.1)}
def one(n):
    lo, la = W[n]; e, N = Transformer.from_crs(4326, 25833, always_xy=True).transform(lo, la); tx, ty = int((e + 250000) // 50000), int((8050000 - N) // 50000); out = []
    z = np.load(os.path.join(os.environ['KYST_DYBDE'], f'{tx}_{ty}.npz'))['z'].astype(float) / -10; X, Y = np.meshgrid(tx * 50000 - 250000 + 25 + 50 * np.arange(1000), 8050000 - ty * 50000 - 25 - 50 * np.arange(1000))
    Lo, La = Transformer.from_crs(25833, 4326, always_xy=True).transform(X, Y); b = (Lo.min() - .02, La.min() - .02, Lo.max() + .02, La.max() + .02); ok = (z > .5) & (z < 3000); m = ok & (distance_transform_edt(ok) * .05 <= 1)   # the sea within 1 km of land
    def stat(tag, a, tr):
        c, r = ~tr * (Lo, La); d = -map_coordinates(a, [r - .5, c - .5], order=1, mode='nearest')[m]; t = z[m]; out.append(f'{n:10} {tag:7} points {m.sum():7}  median error {np.median(abs(d - t)):5.1f} m  says land {np.mean(d <= 0):4.0%}  under 10 m deep, says over 20 m {np.mean(d[t < 10] > 20):4.0%}')
    with rasterio.open('/vsicurl/https://data.source.coop/cboettig/high-seas/gebco-2025-cog.tif') as f: w = from_bounds(*b, f.transform).round_offsets().round_lengths(); stat('GEBCO', f.read(1, window=w).astype(float), f.window_transform(w))
    r = requests.get('https://ows.emodnet-bathymetry.eu/wcs', params=[('service', 'WCS'), ('version', '2.0.1'), ('request', 'GetCoverage'), ('coverageId', 'emodnet__mean'), ('format', 'image/tiff'), ('subset', f'Lat({b[1]:.4f},{b[3]:.4f})'), ('subset', f'Long({b[0]:.4f},{b[2]:.4f})')], timeout=60); r.raise_for_status()
    with rasterio.open(io.BytesIO(r.content)) as f: a = f.read(1).astype(float); a[~np.isfinite(a) | (abs(a) > 1e4)] = 0; stat('EMODnet', a, f.transform)
    return out
if __name__ == '__main__':
    with cf.ProcessPoolExecutor(5) as ex:
        for o in ex.map(one, W): print('\n'.join(o))
