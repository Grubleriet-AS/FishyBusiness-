# What the measurements for the world plan share (docs/planer/verden.md, 29.12.2026): the cache, the world's coast and country lookup
# (Natural Earth 10 m, public domain) and column-wise reading of Overture Maps over HTTP ranges. Nothing here goes into the game.
#   pip install pyarrow pyproj scipy shapely pyshp rasterio
import os, io, sys, struct, zipfile, bisect, functools, requests, numpy as np, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); CACHE = os.path.join(HERE, 'cache')
DOC = os.path.join(ROOT, 'docs', 'planer', 'verden')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'map'))
import ov
# Overture keeps only its two newest releases: the one tools/map/ov.py is pinned to (2026-09-23.1) was gone from the bucket 29.12.2026
RELEASE = os.environ.get('KYST_OV', '2026-12-16.0')
NE = 'https://naturalearth.s3.amazonaws.com/'

def fetch(url, name, **kw):
    f = os.path.join(CACHE, name)
    if not os.path.exists(f):
        r = requests.get(url, timeout=90, **kw); r.raise_for_status(); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'wb').write(r.content)
    return f
def unzip(url, name):
    d = os.path.join(CACHE, name)
    if not os.path.isdir(d): zipfile.ZipFile(fetch(url, name + '.zip')).extractall(d)
    return d
def shp(kind, name):
    import shapefile
    return shapefile.Reader(os.path.join(unzip(f'{NE}10m_{kind}/{name}.zip', name), name))
def dense(a, step, far=1e9):   # a line with its long legs filled in (degrees); legs over `far` are the map's edge, not coast
    out = [a]; d = np.hypot(*np.diff(a, axis=0).T)
    for i in np.nonzero((d > step) & (d < far))[0]:
        n = int(d[i] / step) + 1; t = np.linspace(0, 1, n + 1)[1:-1, None]; out.append(a[i] * (1 - t) + a[i + 1] * t)
    return np.vstack(out)
def xyz(lon, lat):
    lon, lat = np.radians(np.asarray(lon, float)), np.radians(np.asarray(lat, float))
    return np.c_[np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)] * 6371
@functools.lru_cache(None)
def coast(step=0.01):
    return np.vstack([dense(np.array(s.points), step) for s in shp('physical', 'ne_10m_coastline').shapes()])
@functools.lru_cache(None)
def _border():
    from scipy.spatial import cKDTree
    R = shp('cultural', 'ne_10m_admin_0_countries'); f = [x[0] for x in R.fields[1:]]; V, W, N, I = [], [], {}, {}
    for r in R.shapeRecords():
        k = r.record[f.index('ADM0_A3')]; a = dense(np.array(r.shape.points), 0.02, 2); V.append(a); W += [k] * len(a)
        e = r.record[f.index('ISO_A3_EH')]; N[k] = r.record[f.index('NAME')]; I[k] = e if e != '-99' else k
    V = np.vstack(V); return cKDTree(xyz(V[:, 0], V[:, 1])), np.array(W), N, I
def country(lon, lat): T, W, _, _ = _border(); return W[T.query(xyz(lon, lat), workers=-1)[1]]   # by the nearest border point
def names(): return _border()[2]
def iso(): return _border()[3]
@functools.lru_cache(None)
def tiles():   # the coast tiles of 50 x 50 km (equal area), one point in each: [lon, lat, country]
    from pyproj import Transformer
    c = coast(0.05); x, y = Transformer.from_crs(4326, 'ESRI:54034', always_xy=True).transform(c[:, 0], c[:, 1]); t = {}
    for a, b, lo, la in zip((x // 50000).astype(int), (y // 50000).astype(int), c[:, 0], c[:, 1]): t.setdefault((a, b), (lo, la))
    p = np.array(list(t.values())); return p[:, 0], p[:, 1], country(p[:, 0], p[:, 1])

class Sparse(io.RawIOBase):   # as ov.Sparse, with a search that stands thousands of pieces
    def __init__(s, size): s.size, s.pos, s.seg, s.k = size, 0, [], []
    def add(s, a, d): i = bisect.bisect(s.k, a); s.k.insert(i, a); s.seg.insert(i, d)
    def seekable(s): return True
    def readable(s): return True
    def seek(s, o, w=0): s.pos = o if w == 0 else (s.pos + o if w == 1 else s.size + o); return s.pos
    def tell(s): return s.pos
    def readinto(s, b):
        n = min(len(b), s.size - s.pos); i = bisect.bisect_right(s.k, s.pos) - 1
        if i >= 0 and s.pos + n <= s.k[i] + len(s.seg[i]): o = s.pos - s.k[i]; b[:n] = s.seg[i][o:o + n]; s.pos += n; return n
        raise IOError(f'read outside the fetched ranges at {s.pos}+{n}')
def opened(a):
    import pyarrow.parquet as pq
    k, sz = a; n = struct.unpack('<I', ov.rng(k, sz - 8, sz - 5))[0]; t = ov.rng(k, sz - 8 - n, sz - 1); return k, sz, t, pq.read_metadata(io.BytesIO(b'PAR1' + t))
def groups(f, cols, gs, workers=12):   # the row groups gs of an opened file with only these columns
    import pyarrow as pa, pyarrow.parquet as pq
    k, sz, t, m = f; J = []
    for g in gs:
        for i in range(m.num_columns):
            c = m.row_group(g).column(i)
            if any(c.path_in_schema == q or c.path_in_schema.startswith(q + '.') for q in cols): a = c.dictionary_page_offset or c.data_page_offset; J.append((a, a + c.total_compressed_size))
    J.sort(); M = []
    for a, b in J:
        if M and a - M[-1][1] < 200000: M[-1][1] = max(M[-1][1], b)
        else: M.append([a, b])
    sp = Sparse(sz); sp.add(sz - len(t), t)
    with cf.ThreadPoolExecutor(workers) as ex:
        for (a, b), d in zip(M, ex.map(lambda q: ov.rng(k, q[0], q[1] - 1), M)): sp.add(a, d)
    F = pq.ParquetFile(pa.PythonFile(sp, mode='r'), pre_buffer=False)
    for g in gs: yield F.read_row_group(g, columns=cols)
def listing(typ): return ov.ls(f'release/{RELEASE}/{typ}/')
