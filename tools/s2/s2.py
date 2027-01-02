# A summer mosaic of Sentinel-2 per game tile (G3 of docs/planer/grafikk-natur-og-miljo.md): the ground's colour as the satellites see it
# from mid June to August, without clouds, cloud shadows or snow, on the tile's 50 m cells in the game's frame (UTM 33, coast.py).
# From the L2A scenes Element 84 keeps open on AWS (s3://sentinel-cogs, Cloud-Optimised GeoTIFFs, read over HTTPS without an account).
# Licence: the Copernicus Sentinel data are free for any use, commercial too, with the source given: «Contains modified Copernicus
# Sentinel data 2021-2025» (Commission Delegated Regulation (EU) No 1159/2013).
#   the scenes: those of the MGRS squares (100 km) over the tile, 15 June to 31 August 2021-2025, under 60 % cloud (the scene's json),
#   the clearest MAXS per square; each warped to the tile's grid (GDAL picks the overview: 40 m for 50 m cells), the true colour (TCI)
#   averaged, the classification (SCL) by its nearest. A cell counts where SCL says vegetation (4), bare ground (5), water (6) or
#   unclassified (7); clouds (8, 9, 10), cloud shadows (3), snow (11), dark or topographic shadow (2) and no data (0, 1) do not.
#   The colour is the median of the scenes that count (n of them); a cell none counts is 0. nir: the near infrared's median (B08,
#   reflectance x 10 000 / 32), for the trees' leaf type (G4: broad leaves reflect it about twice as much as needles in summer).
#   python3 tools/s2/s2.py tile tx,ty [...]     an .npz per tile in tools/s2/out/tiles (rgb 1000 x 1000 x 3 u8, rows north to south; n)
#   python3 tools/s2/s2.py part k K             the k-th of K shares of the tiles s2.json names (the coast's 168 in tools/map/dybde.json,
#                                               or the islands' in tools/map/xtiles.json), for s2.yml
#   python3 tools/s2/s2.py part k K <coast>     the same of another coast's tiles (tools/map/kyster.json), for kystkart.yml (step 348)
#   a cell no scene sees clear of snow but SNOWN or more see as snow (SCL 11) takes the snow's median ('snow': how many; Svalbard's
#   glaciers, H1b R3), so the ice is white rather than without a colour
import os, sys, json, time, re, urllib.request, urllib.parse, numpy as np
os.environ.setdefault('GDAL_DISABLE_READDIR_ON_OPEN', 'EMPTY_DIR'); os.environ.setdefault('GDAL_HTTP_MAX_RETRY', '4'); os.environ.setdefault('GDAL_HTTP_RETRY_DELAY', '2')
os.environ.setdefault('VSI_CACHE', 'TRUE')
if os.path.exists('/root/.ccr/ca-bundle.crt'): os.environ.setdefault('CURL_CA_BUNDLE', '/root/.ccr/ca-bundle.crt')
import rasterio, mgrs
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from pyproj import Transformer
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out', 'tiles'); os.makedirs(OUT, exist_ok=True)
S3 = 'https://sentinel-cogs.s3.us-west-2.amazonaws.com/'; ROOT = 'sentinel-s2-l2a-cogs/'
YEARS = (2021, 2022, 2023, 2024, 2025); MAXS = 14; GOOD = np.array([4, 5, 6, 7]); TILE = 50000; CELL = 50; SNOW = 11; SNOWN = 3

def ls(prefix):
    out, tok = [], None
    while True:
        u = S3 + '?list-type=2&delimiter=/&prefix=' + prefix + ('&continuation-token=' + urllib.parse.quote(tok) if tok else '')
        for k in range(4):
            try: x = urllib.request.urlopen(u, timeout=60).read().decode(); break
            except Exception:
                if k == 3: raise
                time.sleep(2 ** k)
        out += re.findall(r'<Prefix>([^<]+)</Prefix>', x)[1:]
        m = re.search(r'<NextContinuationToken>([^<]+)</NextContinuationToken>', x)
        if not m: return out
        tok = m.group(1)

SQC = {}
# the scenes of a square: the month listings and every scene's json side by side (north of 74° N a square has hundreds of scenes a
# summer from the overlapping orbits; one at a time took over an hour a tile on Svalbard, H1b R3)
def scenes(sq):
    if sq in SQC: return SQC[sq]
    import concurrent.futures as cf
    z, b, s = sq[:2], sq[2], sq[3:]; got = []
    months = [(y, mo) for y in YEARS for mo in (6, 7, 8)]
    with cf.ThreadPoolExecutor(16) as ex: lists = list(ex.map(lambda m: ls(f'{ROOT}{int(z)}/{b}/{s}/{m[0]}/{m[1]}/'), months))
    ps = []
    for (y, mo), L in zip(months, lists):
        for p in L:
            name = p.rstrip('/').split('/')[-1]; d = int(name.split('_')[2][6:8])
            if mo == 6 and d < 15: continue
            ps.append((p, name))
    def meta(pn):
        p, name = pn
        for k in range(3):
            try: return p, json.load(urllib.request.urlopen(S3 + p + name + '.json', timeout=60))
            except Exception: time.sleep(1 + k)
        return p, None
    with cf.ThreadPoolExecutor(32) as ex:
        for p, j in ex.map(meta, ps):
            if not j: continue
            cc = j['properties'].get('eo:cloud_cover', 100); nd = j['properties'].get('s2:nodata_pixel_percentage', 0)
            if cc < 60 and nd < 90: got.append((cc + nd * 0.3, p))
    got.sort(); SQC[sq] = [p for _, p in got[:MAXS]]; return SQC[sq]

# the MGRS squares over a tile: its 50 m grid sampled every 5 km
LL = Transformer.from_crs(32633, 4326, always_xy=True); MG = mgrs.MGRS()
def squares(tx, ty):
    E0, N1 = tx * TILE - 250000, 8050000 - ty * TILE; out = set()
    for i in range(11):
        for j in range(11):
            lon, lat = LL.transform(E0 + i * 5000, N1 - j * 5000); out.add(MG.toMGRS(lat, lon, MGRSPrecision=0))
    return sorted(out)

def tile(tx, ty):
    t0 = time.time(); E0, N1 = tx * TILE - 250000, 8050000 - ty * TILE; n = TILE // CELL
    tr = from_origin(E0, N1, CELL, CELL); S = []
    for sq in squares(tx, ty): S += scenes(sq)
    rgbs, oks, sns = [], [], []
    for p in S:
        try:
            with rasterio.open('/vsicurl/' + S3 + p + 'TCI.tif') as src, WarpedVRT(src, crs='EPSG:32633', transform=tr, width=n, height=n, resampling=Resampling.average) as v:
                a = v.read()
            if not a.any(): continue
            with rasterio.open('/vsicurl/' + S3 + p + 'SCL.tif') as src, WarpedVRT(src, crs='EPSG:32633', transform=tr, width=n, height=n, resampling=Resampling.nearest) as v:
                c = v.read(1)
            with rasterio.open('/vsicurl/' + S3 + p + 'B08.tif') as src, WarpedVRT(src, crs='EPSG:32633', transform=tr, width=n, height=n, resampling=Resampling.average) as v:
                nir = v.read(1)
        except Exception as e:
            print('  skip', p[-30:], str(e)[:80], flush=True); continue
        ok = np.isin(c, GOOD) & (a.sum(0) > 0); sn = (c == SNOW) & (a.sum(0) > 0)
        if ok.any() or sn.any(): rgbs.append(np.concatenate([a.transpose(1, 2, 0), np.clip(nir / 32, 0, 255).astype(np.uint8)[..., None]], axis=2)); oks.append(ok); sns.append(sn)
    rgb = np.zeros((n, n, 4), np.uint8); cnt = np.zeros((n, n), np.uint8); scnt = np.zeros((n, n), np.uint8)
    if rgbs:
        for r0 in range(0, n, 100):   # the median in strips (14 scenes per square, up to 4 squares)
            st = np.stack([q[r0:r0 + 100] for q in rgbs]).astype(np.float32); ok = np.stack([q[r0:r0 + 100] for q in oks]); sn = np.stack([q[r0:r0 + 100] for q in sns])
            # a cell no scene sees clear of snow, but SNOWN or more see as snow, takes the snow's median: a glacier or a lasting snowfield
            # (Svalbard's glaciers reach the sea; 04.11.2026, H1b R3). Elsewhere the snow stays out, as before
            use = ok | ((ok.sum(0) == 0) & (sn.sum(0) >= SNOWN))[None] & sn
            st[~use] = np.nan
            with np.errstate(all='ignore'): m = np.nanmedian(st, axis=0)
            rgb[r0:r0 + 100] = np.nan_to_num(m).clip(0, 255).astype(np.uint8); cnt[r0:r0 + 100] = ok.sum(0); scnt[r0:r0 + 100] = np.where(ok.sum(0) == 0, use.sum(0), 0)
    np.savez_compressed(os.path.join(OUT, f'{tx}_{ty}.npz'), rgb=rgb[..., :3], nir=rgb[..., 3], n=cnt, snow=scnt)
    print(json.dumps({'tile': [tx, ty], 'squares': squares(tx, ty), 'scenes': len(rgbs), 'covered': round(float((cnt > 0).mean()), 3), 'snow': round(float((scnt > 0).mean()), 3), 's': round(time.time() - t0)}), flush=True)

if __name__ == '__main__':
    if sys.argv[1] == 'tile':
        for a in sys.argv[2:]: tile(*map(int, a.split(',')))
    elif sys.argv[1] == 'part':
        # the tiles s2.json's 'tiles' names: 'coast' (tools/map/dybde.json's 168, s2-1 and s2-2) or 'islands' (tools/map/xtiles.json:
        # Svalbard, Bjørnøya, Hopen and Jan Mayen, H1b R3)
        k, K = int(sys.argv[2]), int(sys.argv[3]); which = json.load(open(os.path.join(HERE, 's2.json'))).get('tiles', 'coast')
        if sys.argv[4:]: which = 'islands'   # (another coast: in runs of neighbours too)
        T = json.load(open(os.path.join(HERE, '..', 'map', 'kyster.json'), encoding='utf-8'))['kyster'][sys.argv[4]]['fliser'] if sys.argv[4:] else json.load(open(os.path.join(HERE, '..', 'map', 'xtiles.json'))) if which == 'islands' else json.load(open(os.path.join(HERE, '..', 'map', 'dybde.json')))['tiles']
        # the islands in runs of neighbours (sorted by row), so a runner lists a square's scenes once for several tiles
        sel = [t for i, t in enumerate(sorted(T, key=lambda t: (t[1], t[0]))) if i * K // len(T) == k] if which == 'islands' else [t for i, t in enumerate(T) if i % K == k]
        for tx, ty in sel:
            if not os.path.exists(os.path.join(OUT, f'{tx}_{ty}.npz')): tile(tx, ty)
