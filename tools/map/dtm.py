# Kartverket's terrain model (Nasjonal høydemodell, digital terrengmodell) for the detail of the ground in 3D (Jonas 02.12.2026:
# «Prøv detaljkartet fra DTM10 likevel»; 3d-verden.md 4.11b2; the plan is docs/planer/dtm-detaljkart.md, Jonas' choices A1 B1 C1 D1).
# The game's heights are Copernicus GLO-30 on 25 m cells; the real ridges, gullies and crags are smaller than that, so the terrain
# model is baked to the ground's normal and the share of the sky it sees at 10 m, which the 3D view lays over the 25 m mesh (D3).
# Geonorge is closed to the cloud session, so .github/workflows/dtm.yml runs the fetching; everything else runs anywhere.
#
# The coast (D1, steg 185): land within REACH (5 km, choice A1) of the sea, in 10 km blocks, a pack per 50 km tile:
#   python3 tools/map/dtm.py plan [out]       the blocks: per tile of the pinned kart- release (python3 tools/map/release.py first) the
#                                             blocks with land within 5 km of the sea, and per block the 100 m cells kept; out/plan.json
#                                             and out/plan.npz (default out = tools/map/out/dtm)
#   python3 tools/map/dtm.py part k n [out]   fetches and bakes the tiles of part k of n (the parts balanced by blocks): a coarse look at
#                                             each tile first (100 m, one request), then each block with data at CELL m with PAD texels
#                                             round it; writes out/packs/dtm-tx-ty-<hash>.wasm and out/part-k.json (what was fetched, how
#                                             much had data, the bytes, the time against Geonorge, the blocks that failed)
#   python3 tools/map/dtm.py join [out]       out/manifest.json from the parts (the layer, the packs, the source and licence, the sums and
#                                             the measures per tile), and the packs as out/dtm-packs-<i>.tar (the release's files)
#   python3 tools/map/dtm.py terms            the service's own terms, Geonorge's metadata and Kartverket's terms pages, into the log
#   python3 tools/map/dtm.py geo              the GeoTIFF's tie point and scale against the box asked, at 5 m and 10 m (dtm.json mode 'geo')
# A part that ended with blocks failed or cut off is not fetched alone: a run by hand (workflow_dispatch, or 'run' + 1 in dtm.json)
# fetches the whole coast again; the manifest says what failed (failed, sums.tiles_missing).
# The prototype (02.12.2026, Gryllefjord, release dtm-3, #dtm1 in view3d/17-draw.js; D3 replaces it):
#   python3 tools/map/dtm.py probe            what Geonorge's catalogue lists as WCS for the terrain models, and their coverages
#   python3 tools/map/dtm.py fetch [out]      each area of dtm.json as heights in decimetres (int16) on its cell, UTM 33, north first
#   python3 tools/map/dtm.py bake src name out   a square of 20.48 km round an area as RGBA (the prototype's file DTM1)
#
# THE LAYER 'dtm' (KMP1, tools/map/pack.py's format; the game reads it from D2):
#   cells   10 m (c 0.01 km) in the national frame (frame.py: x = E + 250 km, y = 8050 km - N), a block of 10 km is 1000 x 1000 texels,
#           rows north first; texel (i, j) of block (bx, by) covers x in [bx 10 km + 10 i m, + 10 m), y likewise.
#   bytes   three per texel, as three planes one after the other (type 'u8x3p': each plane through the median predictor of 'u8p',
#           pack.med8), raw deflate per block:
#             0  the normal's x (east), (v - 128) / 127, so 128 is 0 exactly; n = (x, sqrt(1 - x^2 - z^2), z), y up, z south
#             1  the normal's z (south), the same               (the game's axes)
#             2  the share of the sky the texel sees (8 directions out to 300 m), 1..255 for 0..1; 0 = NO DATA here (the sea beyond
#                the foreshore, land more than 5 km from the sea, or no terrain model): the game takes the mesh's normal there.
#           The curvature is not baked (choice D1): the game reckons it from the normals in its window.
#   packs   one per 10 km block (Jonas 02.12.2026, after the sizes: a 50 km tile was up to 61 MB at Bergen, a block is 0.67 MB on
#           average, so a boat on High fetches 1-4 blocks, a few MB, not a tile's 100 MB): 'dtm-bx-by-<hash>.wasm', kind 'dtm', its
#           header {kind, tile: [tx, ty] (the 50 km tile it lies in), block: [bx, by], blocks: [['dtm', bx, by, offset, length]]}, and
#           in the manifest {file, hash, kind, tile, block, box (the block's km), bytes, tar}; only blocks with a texel with data.
#           The parts write a pack per tile (tile_pack); join splits them into the blocks' packs, the blocks' bytes unchanged.
import os, re, sys, json, time, zlib, hashlib, requests
HERE = os.path.dirname(os.path.abspath(__file__))
S = requests.Session(); S.headers['User-Agent'] = 'kystfiske-dtm/1 (github.com/Grubleriet-AS/FishyBusiness-)'
CFG = json.load(open(os.path.join(HERE, 'dtm.json')))
OUT = os.path.join(HERE, 'out', 'dtm')
E0, N1, BLOCK, TILE = -250000, 8050000, 10000, 50000   # metres (frame.py, without its pyproj)
TEXEL = 10; NB = BLOCK // TEXEL                         # 1000 texels a block
REACH = 5000                                            # land within this of the sea (choice A1, 02.12.2026)
SHORE = 200                                             # and the sea within this of the land (the foreshore the coast draws)
PAD = 32                                                # texels round a block for the normal and the sky (it looks 300 m out)
LICENCE = CFG.get('licence', '')

def get(url, **kw):
    for k in range(4):
        try: return S.get(url, timeout=(20, 240), **kw)
        except Exception:
            if k == 3: raise
            time.sleep(5 * (k + 1))

# ---------------------------------------------------------------------------------------------------------------- the bake
def _k(s):
    import numpy as np
    r = max(1, int(3 * s)); k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2); return k / k.sum()
def blur(A, s):
    from scipy import ndimage
    k = _k(s); return ndimage.convolve1d(ndimage.convolve1d(A, k, axis=1, mode='nearest'), k, axis=0, mode='nearest')
SKY_R = (1, 2, 4, 8, 16, 30)   # texels out along each of the 8 directions
# heights H (metres, rows north first, TEXEL m apart, NaN where there is none) -> the normal's x and z (east, south) and the share of
# the sky every texel sees (0..1; 1 on a flat plain, less in a hollow, about 1 - sin(slope)/2 on an even slope). Heights under 0 count as
# 0 m (the terrain model gives the sea about 0, not «no data»: the trial 02.12.2026 had all of Bergen, Senja and Hammerfest covered); a
# hole in the data is filled from the nearest texel with data, so its edge is no cliff (and the texels of the hole stay «no data»).
def shade(H):
    import numpy as np
    from scipy import ndimage
    H = np.asarray(H, np.float32).copy(); bad = ~np.isfinite(H)
    if bad.all(): return None
    if bad.any(): H = H[tuple(ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True))]
    H = np.maximum(H, 0.0); Hs = blur(H, 0.7); g = float(TEXEL)
    dE = np.zeros_like(Hs); dN = np.zeros_like(Hs)
    dE[:, 1:-1] = (Hs[:, 2:] - Hs[:, :-2]) / (2 * g); dN[1:-1, :] = (Hs[:-2, :] - Hs[2:, :]) / (2 * g)   # rows run south: north - south
    dE[:, 0] = dE[:, 1]; dE[:, -1] = dE[:, -2]; dN[0] = dN[1]; dN[-1] = dN[-2]
    L = np.sqrt(dE * dE + dN * dN + 1); nx = -dE / L; nz = dN / L   # z south: dH/dz = -dH/dN
    P = max(SKY_R); Hp = np.pad(H, P, mode='edge'); h, w = H.shape; occ = np.zeros_like(H)
    for a in range(8):
        dx, dy = np.cos(a * np.pi / 4), np.sin(a * np.pi / 4); best = np.zeros_like(H)
        for r in SKY_R:
            ox, oy = int(round(dx * r)), int(round(dy * r))
            S2 = Hp[P + oy:P + oy + h, P + ox:P + ox + w]; best = np.maximum(best, (S2 - H) / (g * np.hypot(ox, oy)))
        occ += best / np.sqrt(1 + best * best)
    return nx.astype(np.float32), nz.astype(np.float32), (1 - occ / 8).astype(np.float32)
# a block's three planes (uint8, 3 x n x n) from its heights with PAD texels round it, and the texels to keep (n x n): see THE LAYER
def texels(Hpad, keep):
    import numpy as np
    sh = shade(Hpad); n = keep.shape[0]
    if sh is None: return None
    s = slice(PAD, PAD + n); nx, nz, sky = (a[s, s] for a in sh)
    ok = keep & np.isfinite(np.asarray(Hpad, np.float32)[s, s])
    T = np.empty((3, n, n), np.uint8)
    T[0] = np.where(ok, np.clip(np.round(nx * 127 + 128), 1, 255), 128)
    T[1] = np.where(ok, np.clip(np.round(nz * 127 + 128), 1, 255), 128)
    T[2] = np.where(ok, np.clip(np.round(sky * 254) + 1, 1, 255), 0)
    return T
def decode(T):   # the game's reading of a block's planes: nx, ny, nz, sky, data (for the tests and the measures)
    import numpy as np
    x = (T[0].astype(np.float32) - 128) / 127; z = (T[1].astype(np.float32) - 128) / 127; y = np.sqrt(np.maximum(0, 1 - x * x - z * z)); d = T[2] > 0
    return x, y, z, np.where(d, (T[2].astype(np.float32) - 1) / 254, 0), d
def encode_block(T):
    import pack
    return pack.raw_deflate(b''.join(pack.med8(T[c]) for c in range(3)))

# ---------------------------------------------------------------------------------------------------------------- the plan
def kart_dir():
    import release
    d = os.path.join(release.OUT, release.pinned(), 'game')
    if not os.path.exists(os.path.join(d, 'manifest.json')): sys.exit(f'{d} is missing (python3 tools/map/release.py)')
    return d
def kmp_blocks(f, layer):
    data = open(f, 'rb').read(); assert data[:4] == b'KMP1', f
    hl = int.from_bytes(data[4:8], 'little'); head = json.loads(data[8:8 + hl]); at = 8 + hl
    return {(bx, by): zlib.decompress(data[at + o:at + o + ln], -15) for l, bx, by, o, ln, *_ in head['blocks'] if l == layer}
# the land at 100 m of a tile from the 25 m mask (sim packs): land = any of the 16 cells land, sea = any of them sea (so a narrow
# sound stays sea and a skerry land); None where the release has no tile
def land100(d, packs, tx, ty):
    import numpy as np
    f = packs.get((tx, ty))
    if f is None: return None
    M = np.zeros((2000, 2000), np.uint8)
    for (bx, by), raw in kmp_blocks(os.path.join(d, f), 'mask').items():
        i, j = bx - tx * 5, by - ty * 5; M[j * 400:(j + 1) * 400, i * 400:(i + 1) * 400] = np.frombuffer(raw, np.uint8).reshape(400, 400)
    q = (M > 0).reshape(500, 4, 500, 4); return q.any(axis=(1, 3)), ~q.all(axis=(1, 3))
def plan(out):
    import numpy as np
    from scipy import ndimage
    d = kart_dir(); man = json.load(open(os.path.join(d, 'manifest.json'))); os.makedirs(out, exist_ok=True)
    packs = {tuple(p['tile']): p['file'] for p in man['packs'] if p['kind'] == 'sim'}; C = {}
    def L(t):
        if t not in C: C[t] = land100(d, packs, *t)
        return C[t]
    P = REACH // 100 + 2; tiles = {}; keys = []; masks = []; t0 = time.time()
    for tx, ty in sorted(packs, key=lambda t: (t[1], t[0])):
        land, sea = L((tx, ty))
        if not land.any(): continue
        Lp = np.pad(land, P, mode='edge'); Sp = np.pad(sea, P, mode='edge')   # no neighbour: its edge repeated (neither sea nor land made up)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if not (dx or dy): continue
                N = L((tx + dx, ty + dy))
                if N is None: continue
                ys = slice(0, P) if dy < 0 else slice(P, P + 500) if dy == 0 else slice(P + 500, 2 * P + 500); ns = slice(500 - P, 500) if dy < 0 else slice(0, 500) if dy == 0 else slice(0, P)
                xs = slice(0, P) if dx < 0 else slice(P, P + 500) if dx == 0 else slice(P + 500, 2 * P + 500); ms = slice(500 - P, 500) if dx < 0 else slice(0, 500) if dx == 0 else slice(0, P)
                Lp[ys, xs] = N[0][ns, ms]; Sp[ys, xs] = N[1][ns, ms]
        if not Sp.any(): continue
        dsea = ndimage.distance_transform_edt(~Sp) * 100; dland = ndimage.distance_transform_edt(~Lp) * 100
        near = ((Lp & (dsea <= REACH)) | (Sp & (dland <= SHORE)))[P:P + 500, P:P + 500]; nland = (land & near)
        bl = []
        for j in range(5):
            for i in range(5):
                m = near[j * 100:(j + 1) * 100, i * 100:(i + 1) * 100]
                if not (nland[j * 100:(j + 1) * 100, i * 100:(i + 1) * 100]).any(): continue
                bl.append([tx * 5 + i, ty * 5 + j, round(float(m.mean()), 4)]); keys.append((tx * 5 + i, ty * 5 + j)); masks.append(np.packbits(m))
        if bl: tiles[f'{tx},{ty}'] = {'blocks': bl, 'km2': round(float(nland.sum()) / 100, 1)}
        for t in list(C):
            if t[1] < ty - 1: C.pop(t)
    np.savez_compressed(os.path.join(out, 'plan.npz'), keys=np.array(keys, np.int32), masks=np.array(masks, np.uint8))
    M = man['layers']['mask']   # the frame's edges: 25 m cells -> 10 m texels
    layer = dict(c=TEXEL / 1000, ix0=int(M['ix0'] * 25 // TEXEL), iy0=int(M['iy0'] * 25 // TEXEL), nx=int(M['nx'] * 25 // TEXEL), ny=int(M['ny'] * 25 // TEXEL), n=NB, type='u8x3p', kind='dtm', dec='nzs')
    P2 = dict(kart=os.path.basename(os.path.dirname(d)), reach=REACH, shore=SHORE, texel=TEXEL, layer=layer, tiles=tiles,
              blocks=len(keys), km2=round(sum(t['km2'] for t in tiles.values()), 1))
    json.dump(P2, open(os.path.join(out, 'plan.json'), 'w'), indent=0)
    print('plan', {'tiles': len(tiles), 'blocks': len(keys), 'km2 land within reach': P2['km2'], 's': round(time.time() - t0)}, flush=True)
def plan_masks(out):
    import numpy as np
    Z = np.load(os.path.join(out, 'plan.npz')); return {(int(a), int(b)): np.unpackbits(m)[:10000].reshape(100, 100).astype(bool) for (a, b), m in zip(Z['keys'], Z['masks'])}
# the parts side by side: the tiles dealt out largest first to the part with the fewest blocks (as even as the tiles allow)
# (dtm.json 'only': a trial on the tiles named, so the time against Geonorge and the cell are measured before the whole coast)
def parts(P, n):
    load = [0] * n; out = [[] for _ in range(n)]; only = CFG.get('only')
    for t, v in sorted(P['tiles'].items(), key=lambda kv: (-len(kv[1]['blocks']), kv[0])):
        if only and t not in only: continue
        k = load.index(min(load)); out[k].append(t); load[k] += len(v['blocks'])
    return out

# ---------------------------------------------------------------------------------------------------------------- fetching
# one window (UTM 33 metres, e0..e1 x n0..n1) at the cell asked, float32 rows north first, NaN where there is no data. WCS 1.0.0 with
# bbox, width and height (ArcGIS refused WCS 2.0 with scaleSize, 02.12.2026). Returns (array or None, bytes, the last status); a
# failure (no GeoTIFF after the tries) is None and is counted, never raised. The service's own refusal of the request (an OGC exception
# saying a parameter is invalid: «parameter BBOX is invalid» outside its extent, Svalbard, the trial 02.12.2026) is final, not tried
# again, and comes back as the status 'refused': there is no terrain model there.
def window(e0, n0, e1, n1, w, h, tries=4):
    import numpy as np, tifffile, io
    q = [('service', 'WCS'), ('version', '1.0.0'), ('request', 'GetCoverage'), ('coverage', CFG['coverage']), ('crs', 'EPSG:25833'),
         ('bbox', f'{e0},{n0},{e1},{n1}'), ('width', str(w)), ('height', str(h)), ('format', 'GeoTIFF')]
    got = 0; st = None
    for k in range(tries):
        try:
            r = S.get(CFG['wcs'], params=q, timeout=(20, 300)); got += len(r.content); st = r.status_code
            if r.ok and r.content[:4] in (b'II*\x00', b'MM\x00*'):
                with tifffile.TiffFile(io.BytesIO(r.content)) as T:
                    pg = T.pages[0]; A = pg.asarray().astype(np.float32); nod = pg.tags.get(42113); nod = float(nod.value) if nod is not None else None
                    tp = pg.tags.get(33922); sc = pg.tags.get(33550)
                if tp is not None and sc is not None: geo_check(e0, n1, (e1 - e0) / w, (n1 - n0) / h, tp.value, sc.value)
                if A.ndim == 3: A = A[..., 0]
                if nod is not None: A[A == nod] = np.nan
                A[(A < -500) | (A > 3000)] = np.nan
                if A.shape != (h, w): print('  shape', A.shape, 'asked', (h, w), flush=True); A = A[:h, :w] if A.shape[0] >= h and A.shape[1] >= w else None
                if A is not None: return A, got, st
            else:
                msg = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', r.text[:600]))[:300]
                if r.status_code < 500 and r.status_code != 429 and re.search(r'invalid|outside|InvalidParameter', msg, re.I): return None, got, 'refused'
                print('  not a GeoTIFF', st, r.headers.get('content-type'), msg, flush=True)
        except Exception as e: st = repr(e)[:120]; print('  failed', st, flush=True)
        if k < tries - 1: time.sleep(5 * 3 ** k)
    return None, got, st
# the GeoTIFF's own place against the window asked (its tie point is the top-left corner, its scale the cell): a shift of a tenth of a
# cell or more is told once and counted (GEO), so the release says whether the texels lie where the frame says
GEO = {'checked': 0, 'off': 0, 'first': None}
def geo_check(e0, n1, cx, cy, tp, sc):
    GEO['checked'] += 1; got = (float(tp[3]), float(tp[4]), float(sc[0]), float(sc[1]))
    off = max(abs(got[0] - e0), abs(got[1] - n1)) > 0.1 * cx or abs(got[2] - cx) > 0.01 * cx or abs(got[3] - cy) > 0.01 * cy
    if GEO['first'] is None: GEO['first'] = {'asked': [e0, n1, cx, cy], 'got': got}; print('  geo', GEO['first'], flush=True)
    if off:
        GEO['off'] += 1
        if GEO['off'] <= 3: print('  GEO OFF asked', (e0, n1, cx, cy), 'got', got, flush=True)
def geo():   # one window at 5 m and one at 10 m by Gryllefjord: the tie point and the scale against the box asked
    for cell in (5, 10):
        e0, n0, e1, n1 = block_box(82, 35); A, got, st = window(e0, n0, e1, n1, BLOCK // cell, BLOCK // cell); print('geo', cell, 'm', st, None if A is None else A.shape, GEO, flush=True)
def block_box(bx, by, pad=0):   # a block's window in UTM metres (e0, n0, e1, n1), pad metres round it
    e0 = bx * BLOCK + E0; n1 = N1 - by * BLOCK; return e0 - pad, n1 - BLOCK - pad, e0 + BLOCK + pad, n1 + pad
# a block's heights at TEXEL m with PAD texels round it: fetched at CELL m and averaged (CELL 5: 2 x 2)
def block_heights(bx, by, cell=None):
    import numpy as np
    cell = cell or CFG.get('cell', 5); f = TEXEL // cell; pm = PAD * TEXEL; e0, n0, e1, n1 = block_box(bx, by, pm); w = (e1 - e0) // cell
    A, got, st = window(e0, n0, e1, n1, w, w)
    if A is None: return None, got, st
    m = NB + 2 * PAD
    if f > 1:
        import warnings
        with warnings.catch_warnings(), np.errstate(invalid='ignore'): warnings.simplefilter('ignore', RuntimeWarning); A = np.nanmean(A.reshape(m, f, m, f), axis=(1, 3)) if np.isnan(A).any() else A.reshape(m, f, m, f).mean(axis=(1, 3))
    return A.astype(np.float32), got, st
# the same block fetched at 10 m straight from the service (its own resampling) against CELL m averaged here: how far apart the normals
# (degrees) and the sky are on the texels kept, and the time and bytes of each (dtm.json 'compare': how many blocks a part measures)
def compare(bx, by, Tx, H):
    import numpy as np
    t0 = time.time(); H10, got, st = block_heights(bx, by, TEXEL); s10 = time.time() - t0
    if H10 is None: return {'block': [bx, by], 'failed': str(st)}
    T10 = texels(H10, Tx[2] > 0); a = decode(Tx); b = decode(T10); d = a[4] & b[4]
    if not d.any(): return {'block': [bx, by], 'texels': 0}
    dot = np.clip(a[0] * b[0] + a[1] * b[1] + a[2] * b[2], -1, 1); ang = np.degrees(np.arccos(dot))[d]
    r = {'block': [bx, by], 'deg_mean': round(float(ang.mean()), 2), 'deg_p95': round(float(np.percentile(ang, 95)), 2), 'sky_mean': round(float(np.abs(a[3] - b[3])[d].mean()), 4),
         'mb_10m': round(got / 1e6, 1), 's_10m': round(s10, 1), 'steep_5m': round(float((a[1][d] < np.cos(np.radians(40))).mean()), 4), 'steep_10m': round(float((b[1][d] < np.cos(np.radians(40))).mean()), 4)}
    print('  compare 5 m / 10 m', r, flush=True); return r
def block_pack(tx, ty, bx, by, z):   # a block's own pack (THE LAYER: packs)
    hd = {'kind': 'dtm', 'tile': [tx, ty], 'block': [bx, by], 'blocks': [['dtm', bx, by, 0, len(z)]]}
    hj = json.dumps(hd, separators=(',', ':')).encode(); return b'KMP1' + len(hj).to_bytes(4, 'little') + hj + z
def tile_pack(tx, ty, blocks):
    hd = {'kind': 'dtm', 'tile': [tx, ty], 'blocks': []}; body = []; off = 0
    for bx, by, z in blocks: hd['blocks'].append(['dtm', bx, by, off, len(z)]); body.append(z); off += len(z)
    hj = json.dumps(hd, separators=(',', ':')).encode(); return b'KMP1' + len(hj).to_bytes(4, 'little') + hj + b''.join(body)
def part(k, n, out):
    import numpy as np
    P = json.load(open(os.path.join(out, 'plan.json'))); MK = plan_masks(out); mine = parts(P, n)[k]; pd = os.path.join(out, 'packs'); os.makedirs(pd, exist_ok=True)
    print(f'part {k} of {n}: {len(mine)} tiles, {sum(len(P["tiles"][t]["blocks"]) for t in mine)} blocks', flush=True)
    rep = {'part': k, 'of': n, 'tiles': {}}; T0 = time.time()
    for t in mine:
        try: tile_part(t, P, MK, pd, rep)
        except Exception as e:   # one tile that breaks is counted (every block of it as failed) and left, never the part; a run by hand
            # (workflow_dispatch, or 'run' + 1 in dtm.json) fetches the whole coast again
            import traceback; traceback.print_exc()
            rep['tiles'][t] = {'planned': len(P['tiles'][t]['blocks']), 'req': 0, 'mb': 0.0, 'failed': [[bx, by, 'tile: ' + repr(e)[:160]] for bx, by, _ in P['tiles'][t]['blocks']], 'empty': 0, 'refused': 0, 'blocks': 0, 'bytes': 0, 'cover': 0.0, 's': 0, 's_get': 0}
            print(t, 'FAILED', repr(e)[:200], flush=True)
        json.dump(rep, open(os.path.join(out, f'part-{k}.json'), 'w'), indent=0)   # after every tile, so a part cut off keeps what it did
    rep['s'] = round(time.time() - T0); rep['geo'] = GEO; json.dump(rep, open(os.path.join(out, f'part-{k}.json'), 'w'), indent=0); print('part done', rep['s'], 's', flush=True)
def tile_part(t, P, MK, pd, rep):
    import numpy as np
    tx, ty = map(int, t.split(',')); t0 = time.time(); R = {'planned': len(P['tiles'][t]['blocks']), 'req': 0, 'mb': 0.0, 'failed': [], 'empty': 0, 'refused': 0}
    # the coarse look: the tile at 100 m in one request, so a block with no terrain model under its land (Svalbard, Jan Mayen, abroad)
    # is not fetched at 5 m
    C, got, st = window(tx * TILE + E0, N1 - (ty + 1) * TILE, (tx + 1) * TILE + E0, N1 - ty * TILE, 500, 500); R['req'] += 1; R['mb'] += got / 1e6
    done = []; cells = 0; withdata = 0
    for bx, by, _ in P['tiles'][t]['blocks']:
        keep100 = MK[(bx, by)]
        if C is not None:
            i, j = bx - tx * 5, by - ty * 5; c = C[j * 100:(j + 1) * 100, i * 100:(i + 1) * 100]
            if not (np.isfinite(c) & keep100).any(): R['empty'] += 1; cells += int(keep100.sum()) * 100; continue
        H = None
        for again in range(2):   # a block that failed its four tries gets two more after a pause, then it is counted and left
            tb = time.time(); H, got, st = block_heights(bx, by); R['req'] += 1; R['mb'] += got / 1e6; R['s_get'] = R.get('s_get', 0) + time.time() - tb
            if H is not None or st == 'refused': break
            time.sleep(60)
        if st == 'refused': R['refused'] += 1; R['empty'] += 1; cells += int(keep100.sum()) * 100; continue   # outside the service's extent
        if H is None: R['failed'].append([bx, by, str(st)]); cells += int(keep100.sum()) * 100; print(f'  block {bx},{by} failed ({st})', flush=True); continue   # counted in the cover too
        keep = np.repeat(np.repeat(keep100, 10, 0), 10, 1); Tx = texels(H, keep); cells += int(keep.sum())
        if CFG.get('compare') and Tx is not None and len(rep.setdefault('compare', [])) < CFG['compare']: rep['compare'].append(compare(bx, by, Tx, H))
        if Tx is None or not (Tx[2] > 0).any(): R['empty'] += 1; continue
        withdata += int((Tx[2] > 0).sum()); done.append((bx, by, encode_block(Tx)))
    R['s'] = round(time.time() - t0, 1); R['s_get'] = round(R.get('s_get', 0), 1); R['mb'] = round(R['mb'], 1); R['blocks'] = len(done)
    R['cover'] = round(withdata / cells, 4) if cells else 0.0   # of the texels the plan keeps, the share with terrain model
    if done:
        data = tile_pack(tx, ty, done); fn = f'dtm-{tx}-{ty}-{hashlib.sha256(data).hexdigest()[:12]}.wasm'
        open(os.path.join(pd, fn), 'wb').write(data); R['file'] = fn; R['bytes'] = len(data)
    else: R['bytes'] = 0
    rep['tiles'][t] = R
    print(t, {q: R[q] for q in ('planned', 'blocks', 'empty', 'refused', 'cover', 'bytes', 'req', 'mb', 's_get', 's')}, ('FAILED ' + str(R['failed'])) if R['failed'] else '', flush=True)
def join(out):
    import glob
    P = json.load(open(os.path.join(out, 'plan.json'))); tiles = {}; secs = []; comp = []; geos = []
    for f in sorted(glob.glob(os.path.join(out, 'part-*.json'))):
        r = json.load(open(f)); tiles.update(r['tiles']); secs.append(r.get('s')); comp += r.get('compare', []); geos.append(r.get('geo'))
    packs = []; bd = os.path.join(out, 'blocks'); os.makedirs(bd, exist_ok=True)
    for t, R in sorted(tiles.items()):   # every tile's pack split into its blocks' packs
        if not R.get('file'): continue
        tx, ty = map(int, t.split(',')); f = os.path.join(out, 'packs', R['file']); assert os.path.exists(f), R['file']
        data = open(f, 'rb').read(); hl = int.from_bytes(data[4:8], 'little'); hd = json.loads(data[8:8 + hl]); at = 8 + hl
        for l, bx, by, o, ln, *_ in sorted(hd['blocks'], key=lambda e: (e[2], e[1])):
            b = block_pack(tx, ty, bx, by, data[at + o:at + o + ln]); fn = f'dtm-{bx}-{by}-{hashlib.sha256(b).hexdigest()[:12]}.wasm'
            open(os.path.join(bd, fn), 'wb').write(b)
            packs.append(dict(file=fn, hash=fn.split('-')[-1].split('.')[0], kind='dtm', tile=[tx, ty], block=[bx, by], box=[bx * 10, by * 10, bx * 10 + 10, by * 10 + 10], bytes=len(b)))
    want = set(CFG['only']) & set(P['tiles']) if CFG.get('only') else set(P['tiles']); missing = sorted(want - set(tiles)); failed = {t: R['failed'] for t, R in tiles.items() if R['failed']}
    sums = dict(tiles_planned=len(want), trial=bool(CFG.get('only')), tiles_done=len(tiles), tiles_missing=missing, tiles_with_data=sum(1 for R in tiles.values() if R.get('file')), blocks_planned=P['blocks'],
                blocks=sum(R['blocks'] for R in tiles.values()), blocks_empty=sum(R['empty'] for R in tiles.values()), blocks_refused=sum(R.get('refused', 0) for R in tiles.values()), blocks_failed=sum(len(v) for v in failed.values()),
                mb=round(sum(p['bytes'] for p in packs) / 1e6, 1), packs=len(packs), mb_block_max=round(max([p['bytes'] for p in packs] or [0]) / 1e6, 2), mb_fetched=round(sum(R['mb'] for R in tiles.values()), 1), requests=sum(R['req'] for R in tiles.values()),
                s_geonorge=round(sum(R.get('s_get', 0) for R in tiles.values())), s_tiles=round(sum(R['s'] for R in tiles.values())), s_parts=secs, km2=P['km2'],
                geo_checked=sum(g['checked'] for g in geos if g), geo_off=sum(g['off'] for g in geos if g))
    man = dict(v=2, frame='utm33', block=10, tile=50, kart=P['kart'], reach=P['reach'], shore=P['shore'],
               source='Kartverket, ' + CFG.get('title', CFG['coverage']) + ' (' + LICENCE + '), ' + CFG['wcs'] + ' ' + CFG['coverage'],
               layers={'dtm': P['layer']}, packs=packs, sums=sums, failed=failed, compare=comp, geo=[g for g in geos if g],
               per_tile={t: {q: R.get(q) for q in ('planned', 'blocks', 'empty', 'refused', 'cover', 'bytes', 's_get', 's', 'mb')} for t, R in sorted(tiles.items())})
    # the packs as plain tars of at most 1.5 GB each (a release file can be 2 GB; the packs are deflated already): dtm-packs-<i>.tar,
    # each with packs/<file>; the manifest names the tar of every pack
    import tarfile
    groups = [[]]; size = 0
    for p in packs:
        if size + p['bytes'] > 1.5e9 and groups[-1]: groups.append([]); size = 0
        groups[-1].append(p); size += p['bytes']
    for i, g in enumerate(groups):
        if not g: continue
        name = f'dtm-packs-{i}.tar'
        with tarfile.open(os.path.join(out, name), 'w') as t:
            for p in g: t.add(os.path.join(out, 'blocks', p['file']), arcname='packs/' + p['file']); p['tar'] = name
    json.dump(man, open(os.path.join(out, 'manifest.json'), 'w'), separators=(',', ':'))
    print('joined', json.dumps(sums), flush=True)

# the licence, read where it is written: the service's capabilities, Geonorge's metadata of the service, Kartverket's terms pages
def terms():
    try:
        c = get(CFG['wcs'], params={'service': 'WCS', 'request': 'GetCapabilities'}).text
        for tag in ('Fees', 'AccessConstraints', 'Abstract', 'Title'):
            for m in re.findall(rf'<(?:ows:)?{tag}>(.*?)</(?:ows:)?{tag}>', c, re.S)[:2]: print('caps', tag, m.strip()[:400], flush=True)
    except Exception as e: print('caps failed', repr(e)[:200], flush=True)
    for u in CFG.get('terms', []):
        try:
            r = get(u); t = r.text
            if 'json' in (r.headers.get('content-type') or ''):
                j = r.json()
                for kk in ('Title', 'Constraints', 'AccessConstraints', 'UseConstraints', 'OtherConstraintsLinkText', 'OtherConstraintsLink', 'OtherConstraintsAccess', 'ContactOwner'):
                    if kk in j: print('meta', u, kk, json.dumps(j[kk], ensure_ascii=False)[:800], flush=True)
                continue
            txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', t, flags=re.S)))
            print('page', u, r.status_code, flush=True)
            for m in re.finditer(r'.{0,300}(?:CC BY|Creative Commons|lisens|NLOD|navngi|kreditering|©).{0,400}', txt, re.I):
                print('   ', m.group(0).strip(), flush=True)
        except Exception as e: print('page failed', u, repr(e)[:200], flush=True)

# ---------------------------------------------------------------------------------------------------------------- the prototype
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
def fetch(out):
    import numpy as np
    from pyproj import Transformer
    os.makedirs(out, exist_ok=True); cell, step = CFG.get('cell', 10), CFG.get('chunk', 5000)
    tr = Transformer.from_crs('EPSG:4326', 'EPSG:25833', always_xy=True)
    man = {'source': 'Kartverket, ' + CFG.get('title', CFG['coverage']) + ' (' + LICENCE + '), ' + CFG['wcs'] + ' ' + CFG['coverage'], 'cell': cell, 'unit': 'dm', 'nodata': -32768, 'areas': {}}
    for ar in CFG['areas']:
        E, N = tr.transform(ar['lon'], ar['lat']); hf = ar['half']
        e0 = int(E - hf) // step * step; n0 = int(N - hf) // step * step; e1 = int(E + hf + step - 1) // step * step; n1 = int(N + hf + step - 1) // step * step
        W = (e1 - e0) // cell; Hh = (n1 - n0) // cell; Z = np.full((Hh, W), np.nan, np.float32); t0 = time.time()
        for nn in range(n1, n0, -step):
            for ee in range(e0, e1, step):
                A, _, _ = window(ee, nn - step, ee + step, nn, step // cell, step // cell)
                if A is None: continue
                r0 = (n1 - nn) // cell; c0 = (ee - e0) // cell; Z[r0:r0 + A.shape[0], c0:c0 + A.shape[1]] = A[:Hh - r0, :W - c0]
        ok = np.isfinite(Z); Q = np.where(ok, np.clip(np.round(Z * 10), -32000, 32000), -32768).astype(np.int16)
        np.savez_compressed(os.path.join(out, ar['name'] + '.npz'), z=Q, e0=e0, n1=n1, cell=cell)
        man['areas'][ar['name']] = {'e0': e0, 'n1': n1, 'w': int(W), 'h': int(Hh), 'ok': round(float(ok.mean()), 4),
                                    'lo': round(float(np.nanmin(Z)), 1) if ok.any() else None, 'hi': round(float(np.nanmax(Z)), 1) if ok.any() else None}
        print(ar['name'], man['areas'][ar['name']], f'{time.time() - t0:.0f}s', flush=True)
    json.dump(man, open(os.path.join(out, 'manifest.json'), 'w'), indent=0); print('done', flush=True)
# The prototype's bake (02.12.2026, the file the game's #dtm1 reads): a square of SIDE m round an area's centre, 10 m texels (2048 x
# 2048), RGBA8 rows north first: the normal's x and z, the sky (shade above), and the curvature (convex 128-255, concave 0-127) at
# about 20 m. File: b'DTM1', int32 x0, z0 (the game's world metres), int32 size, int32 side (m), then the texels.
SIDE, TEX = 20480, 2048
def bake(src, name, out):
    import numpy as np
    from PIL import Image
    from pyproj import Transformer
    D = np.load(os.path.join(src, name + '.npz')); Z = D['z'].astype(np.float32); cell = int(D['cell']); e0 = int(D['e0']); n1 = int(D['n1'])
    Z[Z == -32768] = np.nan; Z /= 10.0; Z = np.where(np.isfinite(Z), np.maximum(Z, 0.0), 0.0)
    ar = [a for a in CFG['areas'] if a['name'] == name][0]
    E, N = Transformer.from_crs('EPSG:4326', 'EPSG:25833', always_xy=True).transform(ar['lon'], ar['lat'])
    ce = int(round((E - SIDE / 2) / 10)) * 10; cn = int(round((N + SIDE / 2) / 10)) * 10
    c0 = (ce - e0) // cell; r0 = (n1 - cn) // cell; k = SIDE // cell
    sq = Z[r0:r0 + k, c0:c0 + k]; assert sq.shape == (k, k), (sq.shape, k)
    f = 10 // cell; H = sq.reshape(TEX, f, TEX, f).mean(axis=(1, 3)) if f > 1 else sq
    nx, nz, ao = shade(H)
    B = blur(H, 2.0); cv = (np.roll(B, 1, 0) + np.roll(B, -1, 0) + np.roll(B, 1, 1) + np.roll(B, -1, 1) - 4 * B) / 100.0
    cvb = np.clip(-cv * 400.0, -1, 1); sea = H <= 0.05
    R = np.clip(nx * 127.5 + 127.5, 0, 255); G = np.clip(nz * 127.5 + 127.5, 0, 255); Bc = np.clip(ao * 255, 0, 255); A = np.clip(cvb * 127.5 + 127.5, 0, 255)
    R[sea] = 127.5; G[sea] = 127.5; Bc[sea] = 255; A[sea] = 127.5
    T = np.stack([R, G, Bc, A], -1).round().astype(np.uint8); x0 = ce + 250000; z0 = 8050000 - cn
    with open(out, 'wb') as o: o.write(b'DTM1' + np.array([x0, z0, TEX, SIDE], np.int32).tobytes() + T.tobytes())
    Image.fromarray(T[..., :3]).save(out + '.png'); Image.fromarray(T[..., 3]).save(out + '.cv.png')
    print('baked', name, {'x0': x0, 'z0': z0, 'tex': TEX, 'side': SIDE, 'ao': [round(float(ao.min()), 2), round(float(ao.mean()), 2)], 'sea': round(float(sea.mean()), 3)}, flush=True)

if __name__ == '__main__':
    a = sys.argv[1:]; cmd = a[0] if a else ''
    if cmd == 'plan': plan(a[1] if len(a) > 1 else OUT)
    elif cmd == 'part': part(int(a[1]), int(a[2]), a[3] if len(a) > 3 else OUT)
    elif cmd == 'join': join(a[1] if len(a) > 1 else OUT)
    elif cmd == 'terms': terms()
    elif cmd == 'geo': geo()
    elif cmd == 'probe': probe()
    elif cmd == 'fetch': fetch(a[1] if len(a) > 1 else os.path.join(HERE, 'out', 'dtm'))
    elif cmd == 'bake': bake(a[1], a[2], a[3])
    else: sys.exit(__doc__ or 'plan | part k n | join | terms | probe | fetch | bake')
