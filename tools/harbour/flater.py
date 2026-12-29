"""The surfaces of the buildings (steg 320, docs/planer/bygg-2.md B0): sixteen photographed materials in one picture, src/data/flater.b64,
that view3d/07b-byggflater.js reads into a texture array and lays over the models' own colours.

The colour of a wall stays the model's (the paint zones, the snow, the red, the white and the ochre rorbu), so a surface is only what
the eye reads as «wood» or «iron» on top of it, in four planes:
  L     how light the surface is at a point against its own middle (128 = 1.0, 0 to 2): grain, seams, nails, stains
  mask  in which order the surface goes: the paint, the rust, the lichen. 1 is the first place to go, and the values lie evenly, so a part
        that is worn 0.2 has lost a fifth of its surface, the fifth the photograph shows as most worn. Its colour is the layer's `slit`
  nx ny the photographed normal, x along u and y along v
L is kept at 512 x 512, the other three at 256 x 256 (they are smooth), all in grey so the lossy WebP cannot mix them.

The photographs are Poly Haven's (https://polyhaven.com/license, CC0: free for any use, no credit asked; checked 29.12.2026); the ids are
in LAYERS. They are fetched to tools/harbour/out/flater/ (not in git) the first time.

    python3 tools/harbour/flater.py          -> src/data/flater.b64 and tools/harbour/out/flater.png to look at

A new surface goes last in LAYERS: the models carry the number (tools/harbour/byggkit.py)."""
import base64, io, json, os, sys, urllib.request
import numpy as np
try: from PIL import Image                  # (only for making the picture: byggkit.py reads LAYERS under Blender's Python, which has no Pillow)
except ImportError: Image = None
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(HERE, 'out', 'flater'); UA = {'User-Agent': 'texture-fetch/1.0'}
N, M, COLS = 512, 256, 4; LUM = np.array([0.3, 0.59, 0.11], np.float32)

# name, the photograph, metres a tile covers, what the mask is found by and how much of the photograph is worn already (the engine evens that
# part out where the model says it is whole), the worn colour (rgb 0-1), turned a quarter so the grain runs along v
LAYERS = [
    ('tre', 'rough_wood', 0.62, None, 0, (0.46, 0.44, 0.40), False),                      # one weathered board, no seams: every modelled board, pile and beam
    ('malt', 'wood_peeling_paint_weathered', 0.76, 'rb', 0.24, (0.47, 0.42, 0.36), True),   # paint that lets go of the wood
    ('panel', 'distressed_painted_planks', 1.6, 'rb', 0.08, (0.50, 0.45, 0.38), False),     # a painted board wall that is modelled flat
    ('dekk', 'wood_planks_grey', 1.5, None, 0, (0.40, 0.39, 0.36), False),                # grey planks side by side, nailed: a deck or a wall modelled flat
    ('blikk', 'corrugated_iron', 1.12, 'jern', 0, (0.36, 0.19, 0.10), False),             # corrugated iron
    ('plate', 'box_profile_metal_sheet', 2.0, 'jern', 0, (0.38, 0.22, 0.13), False),      # the profiled sheets of a modern hall
    ('eternitt', 'asbestos_sheet_02', 1.8, 'rb', 0.04, (0.42, 0.31, 0.22), False),
    ('skifer', 'roof_slates_03', 3.0, 'lys', 0.03, (0.62, 0.63, 0.58), False),
    ('takstein', 'grey_roof_tiles', 3.0, 'gul', 0.12, (0.58, 0.48, 0.16), False),         # a tile roof modelled flat, yellow with lichen
    ('betong', 'concrete_wall_006', 2.0, 'rb', 0.05, (0.38, 0.27, 0.18), False),
    ('stopt', 'concrete_floor_worn_001', 3.0, 'morkt', 0, (0.30, 0.30, 0.30), False),     # a poured floor
    ('asfalt', 'asphalt_02', 3.0, 'morkt', 0.02, (0.07, 0.07, 0.07), False),
    ('jern', 'rusty_metal_04', 2.0, 'rb', 0.80, (0.33, 0.16, 0.08), False),               # painted iron and steel, and the rust under it
    ('stein', 'dark_rock', 2.42, 'lys', 0.02, (0.55, 0.53, 0.42), False),
    ('begrodd', 'moss_wood', 1.0, 'gronn', 0.70, (0.22, 0.24, 0.08), False),              # wood in the tidal zone
    ('grus', 'low_tide_rocks', 2.17, None, 0, (0.5, 0.5, 0.48), False),
]

# paint lies thick over the grain: how much of the photograph's own light and shade is kept where the paint is whole (a white wall came out as
# grey raw wood on close hold, 29.12.2026)
DEMPET = {'malt': 0.3, 'panel': 0.6}


def fetch(i):
    os.makedirs(SRC, exist_ok=True); need = {'d': 'Diffuse', 'n': 'nor_gl'}
    if all(os.path.exists(os.path.join(SRC, '%s_%s.jpg' % (i, k))) for k in need): return
    get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
    f = json.loads(get('https://api.polyhaven.com/files/' + i))
    for k, m in need.items(): open(os.path.join(SRC, '%s_%s.jpg' % (i, k)), 'wb').write(get(f[m]['1k']['jpg']['url']))


def load(i, k, n):
    return np.asarray(Image.open(os.path.join(SRC, '%s_%s.jpg' % (i, k))).convert('RGB').resize((n, n), Image.LANCZOS), dtype=np.float32) / 255


def measure(D, k):
    """how worn the photograph looks at each point, evened out to 0-1 by rank: rust and bare wood by their warmth, lichen by its yellow ..."""
    r, g, b = D[..., 0], D[..., 1], D[..., 2]; lum = D @ LUM
    x = {'rb': r - b, 'gul': (r + g) / 2 - b, 'gronn': g - (r + b) / 2, 'lys': lum, 'morkt': -lum}[k]; x = blur(x, 1.2)
    o = np.empty(x.size, np.float32); o[np.argsort(x, axis=None, kind='stable')] = np.linspace(0, 1, x.size, dtype=np.float32); return o.reshape(x.shape)


def blur(a, s):
    """a wrapping blur: the tile is laid side by side"""
    f = np.fft.fftfreq(a.shape[0])[:, None] ** 2 + np.fft.rfftfreq(a.shape[1])[None] ** 2
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * np.pi ** 2 * s * s * f), a.shape).astype(np.float32)


def layer(name, pid, how, cov, turn):
    D, Q = load(pid, 'd', N), load(pid, 'n', M); lum = D @ LUM
    m = measure(load('rusty_metal_04', 'd', N), 'rb') if how == 'jern' else measure(D, how) if how else np.zeros((N, N), np.float32)   # (jern: the rust another sheet has)
    own = np.clip((m - (1 - cov)) / 0.06 + 0.5, 0, 1) if cov else np.zeros_like(m)
    # each side of what is worn against its own middle, so the worn colour is as light as it is told; what drifts over the whole tile is
    # taken half down, or the eye finds the tile in a big wall
    a = (lum * (1 - own)).sum() / max((1 - own).sum(), 1); w = (lum * own).sum() / own.sum() if own.sum() > N * N * 0.004 else a
    L = lum / (a * (1 - own) + w * own); L = L / (0.5 + 0.5 * blur(L, N / 5)); L = L / L.mean()
    L = own * L + (1 - own) * (1 + (L - 1) * DEMPET.get(name, 1)); L = L / L.mean()
    nx, ny = Q[..., 0] * 2 - 1, Q[..., 1] * 2 - 1
    if turn: L, m = np.rot90(L), np.rot90(m); nx, ny = np.rot90(-ny), np.rot90(nx)
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((M, M), Image.BOX), dtype=np.float32) / 255
    g = lambda x: np.clip(np.flipud(x), 0, 255).astype(np.uint8)   # the first row is v = 0
    return g(L * 128), g(m * 255), g(nx * 127.5 + 127.5), g(ny * 127.5 + 127.5)


def main():
    rows = (len(LAYERS) + COLS - 1) // COLS; S = np.full((rows * N + (3 * len(LAYERS) + 7) // 8 * M, COLS * N), 128, np.uint8)
    for k, (name, pid, m, how, cov, slit, turn) in enumerate(LAYERS):
        fetch(pid); fetch('rusty_metal_04'); P = layer(name, pid, how, cov, turn)
        y, x = k // COLS * N, k % COLS * N; S[y:y + N, x:x + N] = P[0]
        for j in range(3): q = k * 3 + j; y, x = rows * N + q // 8 * M, q % 8 * M; S[y:y + M, x:x + M] = P[j + 1]
        print('%2d %-9s %-30s L %.2f..%.2f' % (k + 1, name, pid, np.percentile(P[0], 2) / 128, np.percentile(P[0], 98) / 128))
    im = Image.fromarray(S, 'L'); b = io.BytesIO(); im.save(b, 'WEBP', quality=72, method=6); b = b.getvalue()
    open(os.path.join(ROOT, 'src', 'data', 'flater.b64'), 'w').write(base64.b64encode(b).decode())
    im.save(os.path.join(HERE, 'out', 'flater.png')); print(im.size, '%.2f MB' % (len(b) / 1e6))


if __name__ == '__main__': main()
