#!/usr/bin/env python3
"""Hold the game's depth near land against Kartverket's public «Sjøkart - Dybdedata» (WFS, CC BY 4.0) at named harbours.

Developer diagnostic only, not for navigation, and nothing here changes the game or its map (Jonas 22.12.2026: no dredging to make
room for a boat; docs/planer/autonav-2-0.md, valg 12). It answers two questions for a finer depth layer near land:
  - which is closer to the soundings, by how far they are from land: the game's depth today (the 50 m model and the assumed foreshore, and what
    the harbours are dredged to), or a 5 m grid drawn from the chart's own curves, soundings, shoals and drying areas. A third of the
    soundings are kept out of the grid and used for the check;
  - how deep the shallowest place is on the best way from open water to the berth, in each, with 5 m of room to each side.
Needs requests, shapely 2, numpy, scipy, playwright and dist-vec/ with the whole coast (as benk.py).
    python3 tools/autonav/sjoekart.py DIR --fetch [--sted kamoyvaer,traena] [--bilde DIR]     (without --fetch: the GML already in DIR)
Source: https://kartkatalog.geonorge.no/metadata/2751aacf-5472-4850-a208-3532a51c529a
"""
import argparse, asyncio, json, os, sys, time, zlib
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

import numpy as np
from shapely import LineString, Point, Polygon, contains_xy, make_valid, union_all

ROOT = Path(__file__).resolve().parents[2]
URL = 'https://wfs.geonorge.no/skwms1/wfs.dybdedata'
CRS = 'urn:ogc:def:crs:EPSG::25833'
LAYERS = ['Dybdeareal', 'Dybdekurve', 'Dybdepunkt', 'Grunne', 'MudretOmråde', 'Tørrfall', 'Kystkontur', 'KaiBrygge', 'Molo', 'Skjær', 'IkkeKartlagtSjømåltOmr']
HALF, CELL, ROOM = 900, 5.0, 5.0   # metres: half the window, the grid, the room to each side of the way
# the berth (game metres) and the largest boat the bench sailed there (the places the draft of steg 143 dug channels at)
PLACES = {'lindesnes': (287353, 1589780, 'kyst21'), 'alesund-verft': (292750, 1091852, 'sjark'), 'valderoya': (294207, 1085552, 'sjark'),
          'sykkylven-verft': (315566, 1103316, 'kyst21'), 'linesoya-butikk': (502661, 940149, 'sjark'), 'mausund': (439084, 952117, 'kyst21'),
          'norddyroy': (439003, 959873, 'kyst21'), 'flatanger': (543222, 892939, 'kyst21'), 'traena': (620403, 671835, 'kyst21'),
          'samuelsberg': (966055, 325036, 'kyst21'), 'kamoyvaer': (1143102, 132388, 'kyst21')}


def fetch(x, z):
    import requests
    e, n = x - 250000, 8050000 - z
    r = requests.get(URL, timeout=90, params=dict(request='GetFeature', service='WFS', version='2.0.0', srsName=CRS,
                     typeNames=','.join('app:' + v for v in LAYERS), bbox=f'{e-HALF},{n-HALF},{e+HALF},{n+HALF},{CRS}'))
    r.raise_for_status()
    return r.content


def coords(node):
    xy = list(map(float, node.text.split()))
    if len(xy) % 2 or node.get('srsDimension', '2') != '2': raise ValueError('Expected coordinate pairs')
    return list(zip(xy[::2], xy[1::2]))


def ring(shape):
    return Polygon(coords(shape.find('{*}exterior/{*}LinearRing/{*}posList')), [coords(v) for v in shape.findall('{*}interior/{*}LinearRing/{*}posList')])


def geometry(feature):
    shapes = [v for v in feature.iter() if v.get('srsName')]
    if len(shapes) != 1 or shapes[0].get('srsName') != CRS: raise ValueError('Expected one EPSG:25833 geometry')
    shape = shapes[0]; kind = shape.tag.split('}')[-1]
    if kind == 'Point': return Point(coords(shape.find('{*}pos'))[0])
    if kind == 'LineString': return LineString(coords(shape.find('{*}posList')))
    if kind == 'Polygon':
        return make_valid(ring(shape))
    if kind == 'Surface':   # (the county files have the areas so, the service as Polygon)
        G = [make_valid(ring(v)) for v in shape.findall('{*}patches/{*}PolygonPatch')]
        if not G: raise ValueError('A surface with no polygon patch')
        return G[0] if len(G) == 1 else union_all(G)
    raise ValueError(kind)


def parse(content):
    root = ET.fromstring(content); members = root.findall('{*}member')
    if not root.tag.endswith('}FeatureCollection') or root.get('next') or not members or root.find('.//{*}Exception') is not None:
        raise ValueError('Missing or incomplete feature collection')
    out = defaultdict(list)
    for m in members:
        item = m[0]; kind = item.tag.split('}')[-1]
        if kind not in LAYERS: raise ValueError(kind)
        out[kind].append((geometry(item), {v.tag.split('}')[-1]: v.text for v in item if v.text and v.text.strip()}))
    if not out['Dybdeareal']: raise ValueError('No charted depth areas returned in window')
    return root.get('timeStamp'), out


def verts(g):
    """The vertices of a line or of a polygon's edges, no more than a cell apart."""
    parts = getattr(g, 'geoms', [g]); pts = []
    for p in parts:
        if p.geom_type.startswith('Multi') or p.geom_type == 'GeometryCollection': pts += verts(p); continue
        for r in ([p.exterior, *p.interiors] if p.geom_type == 'Polygon' else [p]):
            if r.geom_type == 'Point': continue
            pts += list(r.segmentize(CELL).coords)
    return pts


def surface(F, zc, soundings):
    """The depth between the chart's own numbers, as a function of east and north (metres under chart datum, positive down): linear between
    the curves and the soundings. The coast is at mean high water, about 1.8 zc over chart datum; at a quay the water does not shelve, so
    its line says nothing about the depth."""
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    from scipy.spatial import cKDTree
    pts, val = [], []
    def add(p, d): pts.extend(p); val.extend([d] * len(p))
    for g, a in F['Dybdekurve']: add(verts(g), float(a['dybde']))
    for g, a in F['Tørrfall']: add(verts(g), 0.0)
    quay = [q for name in ('KaiBrygge', 'Molo') for g, _ in F[name] for q in verts(g)]
    coast = [q for g, _ in F['Kystkontur'] for q in verts(g)]
    if quay and coast: d, _ = cKDTree(quay).query(coast); coast = [c for c, k in zip(coast, d) if k > 4]
    add(coast, -1.8 * zc)
    for x, y, d in soundings: add([(x, y)], d)
    pts, val = np.array(pts), np.array(val)
    # one value per half metre: the shallowest
    key = np.round(pts * 2).astype(np.int64); order = np.lexsort((val, key[:, 1], key[:, 0])); key, pts, val = key[order], pts[order], val[order]
    keep = np.r_[True, np.any(np.diff(key, axis=0) != 0, axis=1)]; pts, val = pts[keep], val[keep]
    lin, near = LinearNDInterpolator(pts, val), NearestNDInterpolator(pts, val)
    def at(x, y):
        v = lin(x, y); return np.where(np.isnan(v), near(x, y), v)
    return at


def interval(F, X, Y, zc):
    """The least and the greatest depth the chart gives its own depth area at each point; NaN where it gives none (land)."""
    lo, hi = np.full(X.shape, np.nan), np.full(X.shape, np.nan)
    for g, a in F['Dybdeareal']:
        w = contains_xy(g, X, Y); lo[w], hi[w] = float(a['minimumsdybde']), float(a['maksimumsdybde'])
    for g, _ in F['Tørrfall']:
        w = contains_xy(g, X, Y); lo[w], hi[w] = -1.8 * zc, 0
    return lo, hi


def cells(e, n):
    m = int(2 * HALF / CELL); return np.meshgrid(e - HALF + (np.arange(m) + .5) * CELL, n + HALF - (np.arange(m) + .5) * CELL)


def grid(F, e, n, zc, soundings):
    """The chart as a grid (metres under chart datum, positive down; NaN on land): the surface between its numbers, never outside the
    interval of its own depth area."""
    at = surface(F, zc, soundings); X, Y = cells(e, n); lo, hi = interval(F, X, Y, zc)
    return X, Y, np.clip(at(X, Y), lo, hi), at


# the game's own answer at points in game metres: the 50 m model, what the sounder and Autonav read, and land
PROBE = """async pts => { const P = pts.map(p => ({x:p[0] / 1000, y:p[1] / 1000}));
  await farbNeed([P[0], P[P.length >> 1], P[P.length - 1]], 1.6);
  return {zc:tideZC(P[P.length >> 1]), v:pts.map((p, i) => { const land = isLand(P[i]), f = farbDepth(p[0], p[1]);
    return [land ? null : +depthWater(P[i]).toFixed(2), land ? null : +depthNav(P[i]).toFixed(2), f !== f ? null : +f.toFixed(2)]; })}; }"""


def way_in(Z, cell):
    """For every cell the shallowest depth on the best way to it from the water at the window's edge, with ROOM to each side."""
    from heapq import heappush, heappop
    from scipy.ndimage import distance_transform_edt, grey_erosion
    r = int(round(ROOM / cell)); W = np.where(np.isnan(Z), -99.0, Z); W = grey_erosion(W, footprint=np.hypot(*np.mgrid[-r:r+1, -r:r+1]) <= r + .1)
    R, C = W.shape; best = np.full(W.shape, -np.inf); q = []
    for i in range(R):
        for j in range(C):
            if (i in (0, R-1) or j in (0, C-1)) and W[i, j] > 0: best[i, j] = W[i, j]; heappush(q, (-W[i, j], i, j))
    while q:
        d, i, j = heappop(q); d = -d
        if d < best[i, j]: continue
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                u, v = i + a, j + b
                if 0 <= u < R and 0 <= v < C and min(d, W[u, v]) > best[u, v]: best[u, v] = min(d, W[u, v]); heappush(q, (-best[u, v], u, v))
    return best


def neck(Z, start, cell, best=None):
    """The shallowest depth on the best way from the deep water at the window's edge to within 25 m of the berth (row, column)."""
    if best is None: best = way_in(Z, cell)
    i, j = np.mgrid[0:Z.shape[0], 0:Z.shape[1]]; near = np.hypot(i - start[0], j - start[1]) * cell <= 25
    return float(best[near].max())


async def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('directory', type=Path); ap.add_argument('--fetch', action='store_true'); ap.add_argument('--sted'); ap.add_argument('--bilde', type=Path); ap.add_argument('--rader', type=Path, help='write every sounding checked to a JSON file')
    a = ap.parse_args(); a.directory.mkdir(parents=True, exist_ok=True)
    names = a.sted.split(',') if a.sted else list(PLACES)
    from playwright.async_api import async_playwright
    os.environ.setdefault('KYST_DIST', str(ROOT / 'dist-vec')); sys.path.append(str(ROOT / 'tests'))   # (last: tests/ has a unittest.py of its own)
    from _env import GAME, boot
    from scipy.spatial import cKDTree
    rows = []
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); pg = await b.new_page(); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        await boot(pg, GAME if 'no3d' in GAME else GAME + ',no3d')
        for k in names:
            x, z, boat = PLACES[k]; e, n = x - 250000, 8050000 - z; f = a.directory / (k + '.gml')
            if a.fetch and not f.exists(): f.write_bytes(fetch(x, z)); time.sleep(.5)
            stamp, F = parse(f.read_bytes())
            snd = [(g.x, g.y, float(t['dybde'])) for name in ('Dybdepunkt', 'Grunne') for g, t in F[name] if 'dybde' in t and abs(g.x - e) < HALF and abs(g.y - n) < HALF]
            coast = cKDTree([q for name in ('Kystkontur', 'KaiBrygge', 'Molo') for g, _ in F[name] for q in verts(g)])
            near = [s for s in snd if s[2] > 0]; test = near[::3]; away = coast.query([s[:2] for s in test])[0]; rest = [s for s in snd if s not in set(test)]
            G = await pg.evaluate(PROBE, [[x, z]] + [[s[0] + 250000, 8050000 - s[1]] for s in test]); zc = G['zc']
            *_, at = grid(F, e, n, zc, rest)
            T = np.array([s[2] for s in test]); new = np.array([float(at(s[0], s[1])) for s in test]); game = np.array([np.nan if v[2] is None else v[2] for v in G['v'][1:]], float)
            model = np.array([np.nan if v[0] is None else v[0] for v in G['v'][1:]], float)
            X, Y, Z, _ = grid(F, e, n, zc, snd)
            cells = np.c_[X.ravel() + 250000, 8050000 - Y.ravel()].tolist(); V = []
            for i in range(0, len(cells), 20000): V += (await pg.evaluate(PROBE, cells[i:i+20000]))['v']
            now = np.array([np.nan if v[2] is None else v[2] for v in V], float).reshape(X.shape)
            c = (int(HALF / CELL), int(HALF / CELL)); draft = await pg.evaluate('t => VESSELS[t].draft', boat)
            def err3(v): d = np.abs(np.nan_to_num(v, nan=-1.8 * zc) - T); return [round(float(np.median(d)), 2), round(float(np.quantile(d, .9)), 2), round(float(np.mean(np.nan_to_num(v, nan=-1.8 * zc) - T > 2) * 100))] if len(T) else None
            rows += [dict(sted=k, land=round(float(w)), lodd=float(t), modell50=None if np.isnan(m) else float(m), spillet=None if np.isnan(g) else float(g), sjokart5=round(float(c5), 2)) for w, t, m, g, c5 in zip(away, T, model, game, new)]
            packed = len(zlib.compress(np.nan_to_num(np.clip(np.round((Z + 5) / .2), 1, 255), nan=0).astype(np.uint8).tobytes(), 9))
            print(json.dumps({'sted': k, 'dato': stamp, 'lodd': len(snd), 'sjekk': len(T), 'zc': round(zc, 2), 'avvik50_90_dypere2m': {'modell50': err3(model), 'spillet': err3(game), 'sjokart5': err3(new)},
                              'bat': boat, 'dypgang': draft, 'pakket_kB': round(packed / 1024, 1), 'grunnest_inn': {'spillet': round(neck(now, c, CELL), 1), 'sjokart5': round(neck(Z, c, CELL), 1)}}, ensure_ascii=False), flush=True)
            if a.bilde: draw(a.bilde, k, now, Z, snd, e, n, draft)
        await b.close()
    if a.rader: a.rader.write_text(json.dumps(rows))
    report(rows)
    if err: print('sidefeil', err)


def report(rows):
    """The error (metres) at the soundings kept out: the median, the 90th percentile, and the share more than 2 m deeper than sounded."""
    for lo, hi in ((0, 50), (50, 150), (150, 300), (300, 1e9), (0, 300)):
        R = [r for r in rows if lo <= r['land'] < hi]; out = {'fra_land_m': [lo, hi if hi < 1e9 else None], 'lodd': len(R)}
        for w in ('modell50', 'spillet', 'sjokart5'):
            d = np.array([(r[w] if r[w] is not None else -2.0) - r['lodd'] for r in R])
            if len(R): out[w] = [round(float(np.median(np.abs(d))), 2), round(float(np.quantile(np.abs(d), .9)), 2), '%d %%' % round(100 * np.mean(d > 2))]
        print(json.dumps(out, ensure_ascii=False))


def draw(out, k, now, Z, snd, e, n, draft):
    # where the boat floats at chart datum: dry, too shallow for her, and the depths she has water in. The land is the chart's in both
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.colors import BoundaryNorm, ListedColormap
    from matplotlib.patches import Patch
    m = lambda v: f'{v:g}'.replace('.', ',')
    out.mkdir(parents=True, exist_ok=True); r = 400; lev = [-99, 0, draft, 10, 30, 9999]; col = ['#f3c56b', '#e2703a', '#a9d3ea', '#5fa3d0', '#1f5f99']
    names = ['Tørt ved fjære sjø', f'For grunt for båten (under {m(draft)} m)', f'{m(draft)}–10 m', '10–30 m', 'Over 30 m']; land = ~(Z >= -2.9)
    cmap = ListedColormap(col); cmap.set_bad('#d9d4c7'); fig, ax = plt.subplots(1, 2, figsize=(13, 7.4), layout='constrained')
    for x, v, t in ((ax[0], now, 'I spillet i dag'), (ax[1], Z, 'Fra sjøkartet, ruter på 5 m')):
        x.imshow(np.where(land, np.nan, np.where(np.isnan(v), -9, v)), cmap=cmap, norm=BoundaryNorm(lev, cmap.N), extent=(e - HALF, e + HALF, n - HALF, n + HALF), interpolation='nearest')
        x.set_xlim(e - r, e + r); x.set_ylim(n - r, n + r); x.set_title(t, fontsize=17); x.plot([e], [n], 'k+', ms=18, mew=3); x.set_xticks([]); x.set_yticks([])
    fig.legend(handles=[Patch(color='#d9d4c7', label='Land')] + [Patch(color=c, label=t) for c, t in zip(col, names)] + [plt.Line2D([], [], color='k', marker='+', ms=12, mew=3, ls='', label='Kaia')], loc='outside lower center', ncols=4, fontsize=13, frameon=False)
    fig.savefig(out / f'dybde_{k}.png', dpi=110); plt.close(fig)


if __name__ == '__main__':
    asyncio.run(main())
