# The ground from laser surveys over Copernicus GLO-30 (VK5 del b, step 348, docs/planer/verden.md). GLO-30 is a surface of 30 m cells:
# on an ordinary slope in Scotland it is a metre from the laser's ground, but a sea cliff that rises 24-55 m over 25 m in the laser rises
# 16-22 m in it, and it has the trees and the roofs in it. Norway has Kartverket's 10 m ground there.
# A coast of kyster.json names its surveys in 'laser' (key = the folder in the bucket); only those whose own licence allows commercial use
# (Open Government Licence v3, read per survey in the portal's catalogue 02.01.2027, docs/planer/verden/lisenser.md). The files are
# GeoTIFFs in the British grid named by their square, read over HTTPS without an account, coarsely (HIT m), and averaged on the tile's 25 m
# cells. Where no survey is, the ground stays as it was, and at a survey's edge the difference runs out over KANT cells.
#   python3 tools/map/laser.py tile tx,ty [...]    how much of a tile's land near the sea the surveys cover, and how far GLO-30 is from them
#   python3 tools/map/laser.py prove               the checks of this file, without network
import os, sys, re, json, time, urllib.request, urllib.parse, concurrent.futures as cf
import numpy as np
from scipy import ndimage
import frame, ov
HER = os.path.dirname(os.path.abspath(__file__)); LAGER = os.path.join(HER, 'cache', 'laser'); HIT = 5.0; KANT = 10; NAER = 3.0
BOTTE = 'https://srsp-open-data.s3.eu-west-2.amazonaws.com/'; L = 'ABCDEFGHJKLMNOPQRSTUVWXYZ'

PUNKT = [('Fair Isle', 421300.525, 1072147.239, -1.62516966058, 59.53470794490), ('Butt of Lewis', 151968.652, 966483.780, -6.26091455533, 58.51560361300), ('St Kilda', 9587.909, 899448.996, -8.57854456076, 57.81351838020)]
# a file's square in the British grid from its name (HY1700: 1 km, NB4030: 1 km, HY20: 10 km, NS16NE: 5 km): its corner and its side in m
def rute(navn):
    m = re.match(r'([HNOST][A-HJ-Z])(\d\d|\d{4}|\d{6})(NE|NW|SE|SW)?_', navn)
    if not m: return None
    a, b = L.index(m[1][0]), L.index(m[1][1]); d = m[2]; k = len(d) // 2; s = 100000 // 10 ** k
    e = (((a - 2) % 5) * 5 + b % 5) * 100000 + int(d[:k]) * s; n = ((19 - a // 5 * 5) - b // 5) * 100000 + int(d[k:]) * s
    if m[3]: s //= 2; e += s * (m[3][1] == 'E'); n += s * (m[3][0] == 'N')
    return e, n, s

def _hent(url, n=5):
    for k in range(n):
        try: return urllib.request.urlopen(url, timeout=60).read()
        except Exception:
            if k == n - 1: raise
            time.sleep(2 ** k)
# the files of a survey: [[key, e, n, side]]; a name that is not understood stops the build, rather than leaving a hole
def filer(mappe):
    f = os.path.join(LAGER, mappe.strip('/').replace('/', '-') + '.json')
    if os.path.exists(f): return json.load(open(f))
    ut, t = [], ''
    while True:
        x = _hent(BOTTE + '?list-type=2&prefix=' + urllib.parse.quote(mappe) + ('&continuation-token=' + urllib.parse.quote(t) if t else '')).decode()
        for k in re.findall(r'<Key>([^<]+)</Key>', x):
            if not k.lower().endswith(('.tif', '.tiff')): continue
            r = rute(k.split('/')[-1])
            if not r: raise RuntimeError(f'{k}: the square is not in the name')
            ut.append([k, *r])
        m = re.search(r'<NextContinuationToken>([^<]+)<', x)
        if not m: break
        t = m.group(1)
    if not ut: raise RuntimeError(f'{mappe}: no files')
    os.makedirs(LAGER, exist_ok=True); json.dump(ut, open(f + '.del', 'w')); os.replace(f + '.del', f); return ut

_T = {}
def _tr(a, b):
    from pyproj import Transformer
    if (a, b) not in _T: _T[(a, b)] = Transformer.from_crs(a, b, always_xy=True)
    return _T[(a, b)]
# the British grid to the frame (km) and back, by way of longitude and latitude, as everything else in the pipeline: PROJ's own road straight
# from 27700 to 25833 leaves out the shift between the two datums, and everything lay 70-100 m too far east
def til(e, n): return frame.to_nat(*_tr(27700, 4326).transform(e, n))
def fra(x, y): return _tr(4326, 27700).transform(*frame.to_ll(x, y))
# a file's heights at about HIT m with their places (frame km), the ones inside the tile; None where it has none
def _les(a):
    k, e, n, s, tx, ty = a; import rasterio; from rasterio.enums import Resampling
    for i in range(4):
        try:
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_TIMEOUT='60', GDAL_HTTP_MAX_RETRY='3'), rasterio.open('/vsicurl/' + BOTTE + urllib.parse.quote(k)) as q:
                h, w = max(1, round(q.height * abs(q.res[1]) / HIT)), max(1, round(q.width * abs(q.res[0]) / HIT))
                z = q.read(1, out_shape=(h, w), resampling=Resampling.nearest).astype(np.float32); nd = q.nodata; b = q.bounds
            break
        except Exception:
            if i == 3: raise
            time.sleep(2 ** i)
    return plasser(z, nd, b, tx, ty)
def plasser(z, nd, b, tx, ty):
    ok = np.isfinite(z) & (z > -50) & (z < 1400)   # (Ben Nevis is 1 345 m)
    if nd is not None: ok &= z != nd
    j, i = np.nonzero(ok)
    if not len(j): return None
    x, y = til(b.left + (i + .5) * (b.right - b.left) / z.shape[1], b.top - (j + .5) * (b.top - b.bottom) / z.shape[0])
    c = np.floor((x - tx * 50) / .025).astype(np.int64); r = np.floor((y - ty * 50) / .025).astype(np.int64)
    m = (c >= 0) & (c < 2000) & (r >= 0) & (r < 2000)
    return (r[m] * 2000 + c[m], z[j[m], i[m]].astype(np.float64)) if m.any() else None

# the surveys on the tile's 25 m cells (m, NaN where there is none), a later survey in the list over an earlier one. land: the tile's land
# near the sea, which decides the files that are read at all
def hoyder(tx, ty, land, kyst=None):
    ut = np.full((2000, 2000), np.nan, np.float32); S = ov.COASTS[kyst or ov.COAST].get('laser') or []
    if not S or not land.any(): return ut
    j, i = np.nonzero(land[::4, ::4]); E, N = fra(tx * 50 + (i * 4 + .5) * .025, ty * 50 + (j * 4 + .5) * .025)
    km = set(zip((np.asarray(E) // 1000).astype(int).tolist(), (np.asarray(N) // 1000).astype(int).tolist()))
    for m in S:
        J = [(k, e, n, s, tx, ty) for k, e, n, s in filer(m) if any((a, b) in km for a in range(e // 1000, (e + s) // 1000 or 1) for b in range(n // 1000, (n + s) // 1000 or 1))]
        sum_, n_ = np.zeros(4000000), np.zeros(4000000, np.int32)
        with cf.ThreadPoolExecutor(12) as ex:
            for r in ex.map(_les, J):
                if r: sum_ += np.bincount(r[0], r[1], 4000000); n_ += np.bincount(r[0], minlength=4000000).astype(np.int32)
        h = n_ >= (25 / HIT) ** 2 * .5; ut[h.reshape(2000, 2000)] = (sum_[h] / n_[h]).astype(np.float32)   # (half the cell or more)
    return ut
# the surveys laid into the ground h: their heights where they are, and the difference run out over KANT cells from their edge, so the
# ground has no step there. The difference is a median of the cells round it, so a cliff at the edge does not lift the land behind
def legg(h, las, land):
    har = np.isfinite(las) & land
    if not har.any(): return h
    d = np.where(har, np.nan_to_num(las) - h, 0).astype(np.float32); ut = h + d
    u, (iy, ix) = ndimage.distance_transform_edt(~har, return_indices=True); k = land & ~har & (u < KANT)
    if k.any():
        D = np.where(har, d, np.nan); R = np.stack([np.roll(D, (a, b), (0, 1)) for a in (-2, 0, 2) for b in (-2, 0, 2)])
        import warnings
        with warnings.catch_warnings(): warnings.simplefilter('ignore'); med = np.nan_to_num(np.nanmedian(R, 0))
        ut[k] += med[iy[k], ix[k]] * (1 - u[k] / KANT)
    return ut

def prove():
    bad = 0
    def sjekk(ok, hva, v=''):
        nonlocal bad; bad += not ok; print('OK  ' if ok else 'FAIL', hva, v)
    u = [rute(n) for n in ('HY1700_50CM_DTM_ORKNEY2023.tif', 'NB4030_25CM_DTM_OUTERHEBRIDES2019.tif', 'HY20_1M_DTM_PHASE1.tif', 'NS16NE_50CM_DTM_PHASE3.tif', 'NS16SW_50CM_DTM_PHASE3.tif', 'readme.tif')]
    sjekk(u == [(317000, 1000000, 1000), (140000, 930000, 1000), (320000, 1000000, 10000), (215000, 665000, 5000), (210000, 660000, 5000), None], 'a file\'s square from its name', u)
    # Ordnance Survey's own test points of the British grid (OSTN15): within 6 m without their shift grid, and a file's square lies there, its
    # hole stays out, and its south half is south
    from types import SimpleNamespace as B
    for navn, e, n, lo, la in PUNKT:
        x, y = til(e, n); u, v = frame.to_nat(lo, la); a = float(np.hypot(x - u, y - v) * 1000); sjekk(a < 6, f'{navn} lies where it is', f'{a:.1f} m'); p, q = fra(x, y); sjekk(abs(p - e) + abs(q - n) < .01, 'and back again')
        t = int(x // 50), int(y // 50); z = np.full((200, 200), 7., np.float32); z[:100] = -9999; r = plasser(z, -9999, B(left=e - 500, right=e + 500, bottom=n - 500, top=n + 500), *t)
        o = (r[0] // 2000 + .5) * .025 + t[1] * 50 - y, (r[0] % 2000 + .5) * .025 + t[0] * 50 - x; sjekk((r[1] == 7).all() and np.abs(o).max() < .8 and .2 < o[0].mean() < .3 and abs(o[1].mean()) < .1, 'the file round it with its south half', [round(float(w.mean()), 3) for w in o])
    n = 60; h = np.full((n, n), 20, np.float32); land = np.ones((n, n), bool); land[:, :10] = False; las = np.full((n, n), np.nan, np.float32); las[:, :30] = 24; las[:, 10] = 80   # a cliff at the shore, 4 m higher behind it
    r = legg(h, las, land); sjekk((r[:, 10] == 80).all() and (r[:, 11:30] == 24).all() and (r[:, :10] == 20).all(), 'the survey\'s heights where it is, the cliff with them, and nothing on the sea')
    sjekk(20 < r[30, 31] < 24 and r[30, 31] > r[30, 36] > 20 and (r[:, 41:] == 20).all() and np.abs(np.diff(r[30, 11:])).max() < .5, 'the difference runs out over the cells beside it', [round(float(v), 2) for v in r[30, 28:42:3]])
    las[:] = np.nan; sjekk((legg(h, las, land) == h).all(), 'without a survey the ground is as it was')
    return bad
if __name__ == '__main__':
    if sys.argv[1:] == ['prove']: sys.exit(1 if prove() else 0)
    if sys.argv[1:2] != ['tile']: sys.exit(__doc__ or 'tile tx,ty ... | prove')
    import coast, terrain, national
    for a in sys.argv[2:]:
        tx, ty = map(int, a.split(',')); t0 = time.time(); R = frame.Region('l', tx * 5, ty * 5, tx * 5 + 5, ty * 5 + 5); ix0, iy0, nx, ny = R.grid(.025)
        M = coast.fill(coast.polys_of(coast.features('base/land', R.lonlat_box(1), ['geometry', 'subtype']), lambda s: s == 'land'), .025, ix0, iy0, nx, ny) > 0
        naer = M & (ndimage.distance_transform_edt(np.pad(M, 1, constant_values=True))[1:-1, 1:-1] * .025 <= NAER); las = hoyder(tx, ty, naer); j, i = np.nonzero(naer & np.isfinite(las)); q = slice(None, None, max(1, len(j) // 20000)); j, i = j[q], i[q]
        c = terrain.sample_cop(*frame.to_ll(tx * 50 + (i + .5) * .025, ty * 50 + (j + .5) * .025)) if len(j) else np.zeros(0)
        d = c - las[j, i]; d = d[np.isfinite(d)]; print(json.dumps({'tile': [tx, ty], 'km2': round(float(naer.sum() * .000625)), 'laser': round(float((naer & np.isfinite(las)).sum() / max(naer.sum(), 1)), 3), 'GLO-30 over it': round(float(np.median(d)), 2) if len(d) else None, '90 % within': round(float(np.percentile(np.abs(d), 90)), 1) if len(d) else None, 's': round(time.time() - t0)}), flush=True)
