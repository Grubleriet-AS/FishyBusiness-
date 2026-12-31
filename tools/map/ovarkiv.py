# Our own archive of what a coast is built from (VK1, 29.12.2026, docs/planer/verden.md). Overture deletes a release after about two
# months, and Norway's went that way, so a coast could not be built again from the same map. The archive is every feature the pipeline
# reads (ov.features) for the coast's tiles, with the columns it reads, one parquet file per type, in the order Overture has them, so a
# tile built from it is the same to the byte. Made by .github/workflows/overture.yml and kept as a release overture-<n>, which
# kyster.json names ('arkiv').
#   python3 tools/map/ovarkiv.py lag <coast> <dir>      the archive of a coast of kyster.json, from Overture
#   python3 tools/map/ovarkiv.py hent <coast>           fetches the coast's archive into cache/arkiv/<tag>/ (KYST_ARKIV=<dir>: that one)
import os, sys, json, time, tarfile, numpy as np
import pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
import frame, ov
PAD = 2.5   # km round a tile: the builders ask for up to 2 (frame.Region.lonlat_box)
# the columns the builders read, by type (grep 'features(' in tools/map and tools/steder); one that is not here stops the build
COLS = {'base/land': ['id', 'geometry', 'subtype', 'class', 'names'], 'base/water': ['geometry', 'subtype', 'class', 'names', 'is_salt'],
        'base/land_cover': ['geometry', 'subtype', 'cartography'], 'base/land_use': ['geometry', 'subtype', 'class', 'names'],
        'base/infrastructure': ['geometry', 'subtype', 'class', 'names', 'source_tags'], 'buildings/building': ['geometry', 'class', 'subtype', 'height', 'num_floors'],
        'transportation/segment': ['geometry', 'subtype', 'class', 'road_flags', 'names'], 'divisions/division': ['geometry', 'subtype', 'class', 'names', 'population'],
        'divisions/division_area': ['geometry', 'subtype', 'class', 'country'], 'places/place': ['geometry', 'taxonomy', 'operating_status', 'confidence']}
# over the whole box of the coast, not only its tiles: the land itself (the openness and the distance to land look 150 km out) and the countries
OVER = {'base/land': 'land', 'divisions/division_area': 'country'}
def tile_box(t): return frame.Region('a', t[0] * 5, t[1] * 5, t[0] * 5 + 5, t[1] * 5 + 5).lonlat_box(PAD)
def touches(x0, y0, x1, y1, b): return (x1 >= b[0]) & (x0 <= b[2]) & (y1 >= b[1]) & (y0 <= b[3])

def make(coast, out):
    C = ov.COASTS[coast]; T = [tuple(t) for t in C['fliser']]; B = [tile_box(t) for t in T]; big = tuple(C['boks']); idx = ov.index(coast); os.makedirs(out, exist_ok=True); rep = {}
    for typ, cols in COLS.items():
        t0 = time.time(); f = os.path.join(out, typ.replace('/', '-') + '.parquet'); w = None; n = 0
        jobs = [(k, size, r[0]) for k, (size, rs) in idx[typ].items() for r in rs if any(r[5] >= b[0] and r[3] <= b[2] and r[6] >= b[1] and r[4] <= b[3] for b in (B + [big] if typ in OVER else B))]
        import concurrent.futures as cf
        with cf.ThreadPoolExecutor(8) as ex:
            for t in ex.map(lambda j: ov.fetch_rg(*j, cols + ['bbox'], keep=False), jobs):   # in the index's order, as ov.features joins them
                x0, y0, x1, y1 = (pc.struct_field(t.column('bbox'), k).to_numpy() for k in ('xmin', 'ymin', 'xmax', 'ymax')); m = np.zeros(len(x0), bool)
                for b in B: m |= touches(x0, y0, x1, y1, b)
                if typ in OVER: m |= touches(x0, y0, x1, y1, big) & np.array([s == OVER[typ] for s in t.column('subtype').to_pylist()])
                if not m.any(): continue
                t = t.filter(pa.array(m)).select(cols + ['bbox'])
                for k, v in (('_x0', x0), ('_y0', y0), ('_x1', x1), ('_y1', y1)): t = t.append_column(k, pa.array(v[m], pa.float32()))
                w = w or pq.ParquetWriter(f, t.schema, compression='zstd', compression_level=12); w.write_table(t.cast(w.schema), row_group_size=20000); n += t.num_rows
        if w: w.close()
        rep[typ] = {'n': n, 'bytes': os.path.getsize(f) if w else 0}; print(f'{typ:26} {n:9} features, {rep[typ]["bytes"] / 1e6:7.1f} MB, {len(jobs)} row groups, {time.time() - t0:.0f} s', flush=True)
    json.dump({'kyst': coast, 'overture': ov.RELEASE, 'boks': big, 'fliser': T, 'pad_km': PAD, 'typer': rep}, open(os.path.join(out, 'arkiv.json'), 'w'), indent=1)
    print('total', round(sum(r['bytes'] for r in rep.values()) / 1e6), 'MB for', len(T), 'tiles')

def fetch(coast):
    d = os.environ.get('KYST_ARKIV')
    if d: return d
    tag = ov.COASTS[coast]['arkiv']; d = os.path.join(ov.CACHE, 'arkiv', tag)
    klar = os.path.join(d, 'arkiv.json')
    if os.path.exists(klar): return d
    import release, requests, fcntl
    os.makedirs(d, exist_ok=True)
    with open(d + '.lock', 'w') as l:   # the tiles are built by several processes at once: one fetches, the others wait for it
        fcntl.flock(l, fcntl.LOCK_EX)
        if os.path.exists(klar): return d
        f = os.path.join(d, 'overture.tar'); url = f'https://github.com/{release.REPO}/releases/download/{tag}/overture.tar'
        r = requests.get(url, timeout=900, stream=True)
        if r.status_code != 200: raise RuntimeError(f'the archive {tag} of {coast} is not there ({r.status_code}): {url}')   # not requests' own error: it locks a process pool
        with open(f + '.part', 'wb') as o:
            for c in r.iter_content(1 << 20): o.write(c)
        os.replace(f + '.part', f)
        with tarfile.open(f) as t:   # arkiv.json last: it says that the rest is there
            m = t.getmembers(); t.extractall(d, members=[x for x in m if not x.name.endswith('arkiv.json')], filter='data'); t.extractall(d, members=[x for x in m if x.name.endswith('arkiv.json')], filter='data')
        os.remove(f)
    return d

_A = {}
# An archipelago is a group, not land of its own: its islands and the coastline have their own shapes. The group is sometimes drawn with its
# sounds filled in (Shetland with Yell Sound, 185 km2 of sea; the Outer Hebrides 157 km2: step 346), so it is not 'land' here. chart.py
# reads its name by the class, as before
def uten_grupper(t):
    if 'subtype' not in t.column_names: return t
    i = t.column_names.index('subtype'); return t.set_column(i, 'subtype', pc.if_else(pc.equal(t.column('class'), 'archipelago'), 'archipelago', t.column('subtype')))
def features(typ, box, cols):
    t = _features(typ, box, list(dict.fromkeys(cols + ['class'])) if typ == 'base/land' else cols)
    return uten_grupper(t) if typ == 'base/land' and t is not None else t
def _features(typ, box, cols):
    d = fetch(ov.COAST)
    if 'meta' not in _A: _A['meta'] = json.load(open(os.path.join(d, 'arkiv.json'))); _A['boxes'] = [tile_box(t) for t in _A['meta']['fliser']]
    M = _A['meta']; inn = lambda b: box[0] >= b[0] and box[1] >= b[1] and box[2] <= b[2] and box[3] <= b[3]
    # a box the archive does not cover would come out as open sea or an empty shore: stop instead
    if not (any(inn(b) for b in _A['boxes']) or (typ in OVER and inn(M['boks']))): raise RuntimeError(f'{typ} at {[round(v, 2) for v in box]} is outside the archive of {ov.COAST} ({len(M["fliser"])} tiles): add the tile to kyster.json and make the archive again')
    miss = [c for c in cols if c not in COLS[typ] + ['bbox']]
    if miss: raise RuntimeError(f'the archive has no column {miss} of {typ}: add it to COLS in ovarkiv.py and make the archive again')
    if not M['typer'][typ]['n']: return None
    F = pc.field; t = pq.read_table(os.path.join(d, typ.replace('/', '-') + '.parquet'), columns=list(dict.fromkeys(cols + ['bbox'])),
                                   filters=(F('_x1') >= box[0] - 1e-4) & (F('_x0') <= box[2] + 1e-4) & (F('_y1') >= box[1] - 1e-4) & (F('_y0') <= box[3] + 1e-4))
    b = {k: pc.struct_field(t.column('bbox'), k).to_numpy() for k in ('xmin', 'ymin', 'xmax', 'ymax')}   # the same test as ov.features, on the same numbers
    return t.filter(pa.array(touches(b['xmin'], b['ymin'], b['xmax'], b['ymax'], box)))

if __name__ == '__main__':
    if sys.argv[1:2] == ['lag']: make(sys.argv[2], sys.argv[3])
    elif sys.argv[1:2] == ['hent']: print(fetch(sys.argv[2]))
    else: sys.exit(__doc__ or 'lag <coast> <dir> | hent <coast>')
