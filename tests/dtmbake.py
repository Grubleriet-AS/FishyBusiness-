# The bake of the detail map from the terrain model (DTM D1, steg 185, 02.12.2026; tools/map/dtm.py, docs/planer/dtm-detaljkart.md):
# the normal on a known slope, the sky in an artificial valley and on a plain, the texels with no data, and the bytes of a block and a
# pack read back as the game will read them. Pure Python, no browser: python3 tests/dtmbake.py
import os, sys, json, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path = [q for q in sys.path if os.path.abspath(q or '.') != HERE]   # tests/unittest.py would stand in for the standard library's (scipy imports it)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'tools', 'map'))
import numpy as np
import dtm, pack

ok = lambda c: 'OK  ' if c else 'FEIL'
n = 64; P = dtm.PAD; m = n + 2 * P; g = dtm.TEXEL
ix = np.arange(m) * g; X, Y = np.meshgrid(ix, ix)   # X east, Y south (rows north first), metres
keep = np.ones((n, n), bool); c = slice(8, n - 8)   # the middle, away from the block's edge

# 1. a plane rising 0.3 to the east and 0.2 to the south: n = (-0.3, 1, -0.2) / |.| (x east, y up, z south)
H = 1000 + 0.3 * X + 0.2 * Y
x, y, z, sky, d = dtm.decode(dtm.texels(H, keep)); L = np.sqrt(1 + 0.09 + 0.04)
ex, ez = -0.3 / L, -0.2 / L; q = 1 / 127   # one step of the byte
print(ok(abs(x[c, c] - ex).max() <= q / 2 + 1e-6), 'skråplan: normalens x', round(float(x[c, c].mean()), 4), 'ventet', round(ex, 4))
print(ok(abs(z[c, c] - ez).max() <= q / 2 + 1e-6), 'skråplan: normalens z (sør)', round(float(z[c, c].mean()), 4), 'ventet', round(ez, 4))
print(ok(abs(y[c, c].mean() - 1 / L) < 2 * q), 'skråplan: normalens y', round(float(y[c, c].mean()), 4), 'ventet', round(1 / L, 4))

# 2. a plain sees all the sky; an even slope sees 1 - sin(slope) / 2 in the limit (half the directions look up it): here the bake's own
#    eight directions, the uphill ones at their angles
x, y, z, sky, d = dtm.decode(dtm.texels(np.full((m, m), 50.0), keep))
print(ok(abs(sky - 1).max() < 0.005 and abs(x).max() == 0 and abs(z).max() == 0), 'slette: hele himmelen og normalen rett opp', round(float(sky.min()), 4))

# 3. an artificial valley along the south: walls of slope s east and west of the bottom, out past the sky's reach (300 m). At the
#    bottom two of the eight directions look straight up a wall (tan s), four up it at 45 degrees (tan s/sqrt 2), two along the valley
s = 0.6; b0 = m // 2; H = 200 + s * np.abs(X - b0 * g)
x, y, z, sky, d = dtm.decode(dtm.texels(H, keep)); j = b0 - P
sn = lambda t: t / np.sqrt(1 + t * t); want = 1 - (2 * sn(s) + 4 * sn(s / np.sqrt(2))) / 8
print(ok(abs(sky[c, j].mean() - want) < 0.01), 'dal: himmellyset i bunnen', round(float(sky[c, j].mean()), 4), 'ventet', round(float(want), 4))
row = sky[n // 2, j:j + 20]
print(ok(bool(np.all(np.diff(row[:12]) >= -1e-6)) and row[0] < 0.8 and row[0] < row[11] - 0.05), 'dal: mer himmel oppover lia', [round(float(v), 3) for v in row[:12:3]])
print(ok(abs(x[c, j + 10].mean() + sn(s)) < 2 * q and abs(x[c, j - 10].mean() - sn(s)) < 2 * q), 'dal: liene heller inn mot bunnen', round(float(x[c, j + 10].mean()), 3), round(float(x[c, j - 10].mean()), 3))

# 4. no data: a texel the plan does not keep, or with no height, is 0 in the sky byte (the game takes the mesh's normal there); a kept
#    texel with data never is
H = 1000 + 0.3 * X; H[P + 10:P + 20, P + 10:P + 20] = np.nan; K = keep.copy(); K[:, 40:] = False
T = dtm.texels(H, K)
print(ok((T[2][10:20, 10:20] == 0).all() and (T[2][:, 40:] == 0).all() and (T[2][K & np.isfinite(H[P:P + n, P:P + n])] > 0).all()), 'ingen data: 0 der planen ikke har land eller høyden mangler, ellers over 0')
print(ok(abs(dtm.decode(T)[0][30:40, 0:8].mean() + 0.3 / np.sqrt(1.09)) < 2 * q), 'ingen data: et hull gir ingen klippe i kanten (fylt fra naboen)')
print(ok(dtm.texels(np.full((m, m), np.nan), keep) is None), 'ingen data: en blokk uten høyder gir ingenting')

# 5. the bytes: three planes through the median predictor, raw deflate; read back as the game will (pack.unmed8), and a pack's header
T = dtm.texels(1000 + 0.3 * X + 40 * np.sin(Y / 70.0), keep); z = dtm.encode_block(T); raw = zlib.decompress(z, -15)
back = np.stack([pack.unmed8(raw[k * n * n:(k + 1) * n * n], n) for k in range(3)]).astype(np.uint8)
print(ok(len(raw) == 3 * n * n and np.array_equal(back, T)), 'blokka: tre plan, lest tilbake likt', len(z), 'byte')
data = dtm.tile_pack(16, 6, [(80, 30, z), (81, 30, z)]); hl = int.from_bytes(data[4:8], 'little'); hd = json.loads(data[8:8 + hl])
f = os.path.join(HERE, 'out', 'dtmbake.wasm'); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'wb').write(data)
bl = dtm.kmp_blocks(f, 'dtm')
print(ok(data[:4] == b'KMP1' and hd['kind'] == 'dtm' and hd['tile'] == [16, 6] and sorted(bl) == [(80, 30), (81, 30)] and bl[(81, 30)] == raw), 'pakken: KMP1, laget dtm, blokkene på plass')
# the layer in the frame: 10 m texels over the 25 m mask's frame, whole blocks
Lr = dict(c=0.01, ix0=-15000, iy0=-95000, nx=160000, ny=267000, n=1000)
print(ok(all(Lr[k] % Lr['n'] == 0 for k in ('ix0', 'iy0', 'nx', 'ny')) and dtm.NB == Lr['n'] and dtm.block_box(80, 30) == (550000, 7740000, 560000, 7750000)), 'rammen: blokk (80, 30) er E 550-560 km, N 7740-7750 km')

# 6. a pack per 10 km block (02.12.2026): join splits the parts' tile packs into the blocks' own packs, the bytes unchanged, each
#    with its block and its box in the manifest, and the tars hold them
import tempfile, tarfile
with tempfile.TemporaryDirectory() as o:
    os.makedirs(os.path.join(o, 'packs')); z2 = dtm.encode_block(dtm.texels(1000 + 0.1 * Y, keep))
    tp = dtm.tile_pack(16, 6, [(80, 30, z), (81, 31, z2)]); open(os.path.join(o, 'packs', 'dtm-16-6-x.wasm'), 'wb').write(tp)
    json.dump({'kart': 'kart-0', 'reach': 5000, 'shore': 200, 'layer': Lr, 'tiles': {'16,6': {'blocks': [[80, 30, 1], [81, 31, 1]], 'km2': 1}}, 'blocks': 2, 'km2': 1}, open(os.path.join(o, 'plan.json'), 'w'))
    json.dump({'part': 0, 'of': 1, 's': 1, 'tiles': {'16,6': {'planned': 2, 'blocks': 2, 'empty': 0, 'refused': 0, 'cover': 1.0, 'bytes': len(tp), 'req': 3, 'mb': 1.0, 's': 1, 's_get': 1, 'failed': [], 'file': 'dtm-16-6-x.wasm'}}}, open(os.path.join(o, 'part-0.json'), 'w'))
    only = dtm.CFG.pop('only', None); dtm.join(o)
    if only: dtm.CFG['only'] = only
    m = json.load(open(os.path.join(o, 'manifest.json'))); P2 = {tuple(p.get('block', [])): p for p in m['packs']}
    good = len(m['packs']) == 2 and set(P2) == {(80, 30), (81, 31)} and P2[(81, 31)]['box'] == [810, 310, 820, 320] and P2[(80, 30)]['tile'] == [16, 6]
    if good:
        with tarfile.open(os.path.join(o, P2[(81, 31)]['tar'])) as t: b = t.extractfile('packs/' + P2[(81, 31)]['file']).read()
        f2 = os.path.join(o, 'b.wasm'); open(f2, 'wb').write(b); hb = json.loads(b[8:8 + int.from_bytes(b[4:8], 'little')])
        good = hb['block'] == [81, 31] and dtm.kmp_blocks(f2, 'dtm') == {(81, 31): zlib.decompress(z2, -15)} and len(b) == P2[(81, 31)]['bytes']
    print(ok(good), 'en pakke per blokk: join deler flispakkene, bytene uendret, blokken og boksen i manifestet', [p['file'] for p in m['packs']])
