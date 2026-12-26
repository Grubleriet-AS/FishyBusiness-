#!/usr/bin/env python3
"""The chart's own depths round every harbour and trade place, on a 5 m grid (steg 287, DY1; docs/planer/dybde-naer-land.md).

Kartverket's «Sjøkart - Dybdedata» (CC BY 4.0) is fetched per county from Geonorge: the depth curves, the soundings, the shoals, the drying
areas, the coast and the real quays. Round each place the game has a grid of 360 x 360 cells of 5 m is drawn between the chart's own
numbers, every cell with a mark that says how sure the depth is, and every third sounding is kept out and used to measure the error, of
the new grid and of the depth the game has today. Nothing in the game reads it yet, nothing is dug and no quay is moved (Jonas
22.12.2026). The chart is not for navigation here, and the game says so.

    python3 tools/map/sjokart.py steder DIR [--dele 1/3]   the places, their berths and the boats they take, from the game itself
    python3 tools/map/sjokart.py hent DIR [--fylke 31,46]  the counties from Geonorge, cut to the places' windows (DIR/kutt)
    python3 tools/map/sjokart.py lag DIR                   the grids (DIR/sjokart/<id>.npz and .bin) and the soundings kept out
    python3 tools/map/sjokart.py spill DIR [--dele 1/3]    what the game has today at those soundings
    python3 tools/map/sjokart.py rapport DIR               the manifest, and the tables (DIR/rapport.md)
    python3 tools/map/sjokart.py prove DIR GML-DIR         the eleven harbours of the plan from the county files, against the service's own
                                                           answer (the GML files tools/autonav/sjoekart.py --fetch wrote)
    python3 tools/map/sjokart.py bilde DIR OUT --sted id,id  the chart itself beside the grid drawn from it (matplotlib)
steder and spill need dist-vec/ with the whole coast (KYST_DIST) and playwright; the rest numpy, scipy, shapely 2 and requests.
.github/workflows/sjokart.yml runs them in this order and keeps the result as a release sjokart-<run number>. The surface between the
numbers, the way in and the reading of the features are tools/autonav/sjoekart.py's, the tool the plan's eleven harbours were measured with.
"""
import argparse, asyncio, datetime, json, os, pickle, sys, time, zipfile, zlib
import xml.etree.ElementTree as ET
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import shapely

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'autonav'))
import sjoekart as SK   # noqa: E402

CFG = json.loads((Path(__file__).with_name('sjokart.json')).read_text(encoding='utf-8'))
HALF, CELL = SK.HALF, SK.CELL
N = int(2 * HALF / CELL)
MARGIN = 400            # metres of chart read outside the window, so two windows over the same water give the same depth there
AREAS = ('Landareal', 'IkkeKartlagtSjømåltOmr')          # besides sjoekart's own layers
QUAYS = ('KaiBrygge', 'PirKant')                          # a quay a boat lies along; not Utstikker (a marina's narrow pontoons)
KINDS = set(SK.LAYERS) | set(AREAS) | set(QUAYS)
# how sure a cell's depth is (the grid's own mark, class)
LAND, SURE, LOOSE, DRY, BLANK = 0, 1, 2, 3, 4
CLASSES = {LAND: 'land', SURE: 'sikker: kurver eller lodd like ved', LOOSE: 'usikker: bare intervallet kartet gir', DRY: 'tørrfall',
           BLANK: 'ikke kartlagt'}
# A depth is sure where the chart's own interval there says enough (no wider than 5 m, or than its least depth), or a curve or a sounding is
# within 10 m. Measured on the soundings kept out (22.12.2026, rapport «Hvor sikker»): in «0.5-10 m» with nothing within 10 m the error is
# 2-2.5 m in the middle and a third are more than 2 m too deep; everywhere else it is under a metre, however far the nearest number is
NARROW, NEAR = CFG['smalt_m'], CFG['naer_m']
BOATS = ['skiff', 'sjark', 'kyst21', 'storst']
UNSURE = set(json.loads((ROOT / 'src' / 'data' / 'innseiling.json').read_text(encoding='utf-8')).get('usikre', []))


def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def write(p, v): Path(p).parent.mkdir(parents=True, exist_ok=True); Path(p).write_text(json.dumps(v, ensure_ascii=False), encoding='utf-8')


def places(d):
    """The places, from every part steder wrote."""
    P = {}
    for f in sorted(Path(d).glob('steder*.json')): P.update(read(f))
    if not P: sys.exit('no places: run steder first')
    for q in P.values():
        # (the window's middle on whole 5 m of the national grid: every window has its cells in the same places)
        q['e'], q['n'] = round((q['x'] - 250000) / CELL) * CELL, round((8050000 - q['z']) / CELL) * CELL
    return P


# ---- the game: the places and what it has today ----
STEDER = """async ([i, n]) => { const out = {}, V = VESSELS, sleep = ms => new Promise(r => setTimeout(r, ms));
  const P = PORTS.filter(q => !(typeof HAVN !== 'undefined' && HAVN.shut && typeof isBerth === 'function' && isBerth(q.id))).filter((q, k) => k % n === i - 1);
  for (const pt of P){ await mapPreload([pt.p], [['sim', 3], ['chart', 3], ['vec', 1.5]]); await farbNeed([pt.p], 1.6);
    const pose = async t => { let b = null; for (let k = 0; k < 40; k++){ b = berthPose(pt.id, t, 'main'); if (Object.keys(BERTHPOSE).some(q => q.startsWith(pt.id + '|' + t + '|main'))) break; await sleep(100); } return b; };
    // (the boats the quay takes; grense: those src/data/innseiling.json keeps away today, for the depth the game has today)
    const boats = {}; for (const t in V){ const hav = V[t].cls === 'hav'; if (pt.havOnly && !hav) continue; const w = hav ? placeWhy(pt, t) : null, g = hav ? innWhy(pt, t) : null; if (w && !g) continue;
      const b = await pose(t); if (!b) continue; boats[t] = {T:V[t].draft, L:b.Lb, B:b.Bb, x:+(b.x * 1000).toFixed(1), z:+(b.y * 1000).toFixed(1), hd:+b.hd.toFixed(4)}; if (g) boats[t].grense = true; }
    const f = quayFace(pt.id, 'main'), bt = boats.kyst21 || boats.sjark || Object.values(boats)[0], c = bt ? [bt.x, bt.z] : f ? [f.x, f.z] : [pt.p.x * 1000, pt.p.y * 1000], ll = natLL(pt.p);
    out[pt.id] = {navn:pt.name, slag:pt.havOnly ? 'havmottak' : pt.sted || (pt.mottak ? 'mottak' : 'havn'), lat:+ll.lat.toFixed(4), lon:+ll.lon.toFixed(4), x:c[0], z:c[1], px:+(pt.p.x * 1000).toFixed(1), pz:+(pt.p.y * 1000).toFixed(1),
      zc:+tideZC(pt.p).toFixed(3), kai:f ? [Math.round(f.hl * 2), f.unit ? 'enhet' : 'kai'] : null, bater:boats}; }
  return out; }"""


async def page(pw):
    os.environ.setdefault('KYST_DIST', str(ROOT / 'dist-vec'))
    if str(ROOT / 'tests') not in sys.path: sys.path.append(str(ROOT / 'tests'))   # (last: tests/ has a unittest.py of its own)
    here = os.getcwd()
    from _env import GAME, boot
    os.chdir(here)   # (_env goes to tests/out)
    b = await pw.chromium.launch(); pg = await b.new_page(); err = []; pg.on('pageerror', lambda e: err.append(str(e)[:300]))
    await boot(pg, GAME if 'no3d' in GAME else GAME + ',no3d')
    return b, pg, err


async def steder(d, part):
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b, pg, err = await page(pw); P = await pg.evaluate(STEDER, part); await b.close()
    write(d / ('steder-%d.json' % part[0]), P); print('steder', part, len(P), 'sidefeil', err, flush=True)
    if err or not P: sys.exit(1)


async def spill(d, part):
    """The game's own depth today at every sounding that was kept out: the 50 m model, and what she sails by (17-farbar.js farbDepth)."""
    from playwright.async_api import async_playwright
    files = sorted((d / 'lodd').glob('*.json')); mine = files[part[0] - 1::part[1]]
    out = {}
    async with async_playwright() as pw:
        b, pg, err = await page(pw)
        for f in mine:
            R = read(f)
            if not R: continue
            V = (await pg.evaluate(SK.PROBE, [[r['e'] + 250000, 8050000 - r['n']] for r in R]))['v']
            out[f.stem] = [[v[0], v[2]] for v in V]
        await b.close()
    write(d / ('spill-%d.json' % part[0]), out); print('spill', part, len(out), 'sidefeil', err, flush=True)
    if err: sys.exit(1)


# ---- Geonorge: a county's file, cut to the windows ----
def order(code, name):
    """The county's file from Geonorge's download service, as its address, when it is ready."""
    import requests
    o = {'downloadAsBundle': False, 'usageGroup': 'Næringsliv', 'softwareClient': 'python-requests', 'orderLines': [{'metadataUuid': CFG['uuid'],
         'areas': [{'code': code, 'type': 'fylke', 'name': name}], 'formats': [{'name': 'GML'}], 'projections': [{'code': '25833'}]}]}
    r = requests.post(CFG['nedlasting'] + '/order', json=o, timeout=120); r.raise_for_status(); J = r.json()
    for _ in range(60):
        f = J['files'][0]
        if f['status'] == 'ReadyForDownload': return f['downloadUrl'], f['name']
        if f['status'] not in ('WaitingForProcessing', 'Processing'): raise RuntimeError('%s: %s' % (name, f['status']))
        time.sleep(10); r = requests.get(CFG['nedlasting'] + '/order/' + J['referenceNumber'], timeout=60); r.raise_for_status(); J = r.json()
    raise RuntimeError(name + ': not ready after ten minutes')


def download(code, name, path):
    import requests
    for k in range(4):
        try:
            url, what = order(code, name)
            with requests.get(url, stream=True, timeout=(30, 300)) as s:
                s.raise_for_status()
                with open(str(path) + '.del', 'wb') as h:
                    for c in s.iter_content(1 << 20): h.write(c)
            with zipfile.ZipFile(str(path) + '.del') as z:
                if z.testzip(): raise RuntimeError('damaged: ' + what)
            os.replace(str(path) + '.del', path); return
        except Exception as e:
            if k == 3: raise
            print('  again', name, repr(e)[:200], flush=True); time.sleep(5 * 3 ** k)


def county(a):
    """One county: fetched when it is not there, read as a stream, and every feature that reaches a window kept with it."""
    d, code, name, W, keep = a; t0 = time.time(); path = d / 'fylker' / (code + '.zip'); path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists(): download(code, name, path)
    ids = list(W); r = HALF + MARGIN
    x0, x1 = np.array([W[k][0] - r for k in ids]), np.array([W[k][0] + r for k in ids]); y0, y1 = np.array([W[k][1] - r for k in ids]), np.array([W[k][1] + r for k in ids])
    out, seen, date = defaultdict(list), 0, ''
    with zipfile.ZipFile(path) as z:
        G = [v for v in z.namelist() if v.lower().endswith('.gml')]
        if len(G) != 1: raise ValueError('%s: expected one GML file, got %s' % (name, z.namelist()))
        with z.open(G[0]) as f:
            root = None
            for ev, el in ET.iterparse(f, events=('start', 'end')):
                if root is None: root = el; continue
                if ev != 'end' or not el.tag.endswith('}featureMember'): continue
                item = el[0]; kind = item.tag.split('}')[-1]; seen += 1
                if kind in KINDS:
                    xy = np.concatenate([np.array(v.text.split(), float) for v in item.iter() if v.tag.endswith('}posList') or v.tag.endswith('}pos')])
                    e0, e1, n0, n1 = xy[::2].min(), xy[::2].max(), xy[1::2].min(), xy[1::2].max()
                    hit = np.flatnonzero((x0 <= e1) & (x1 >= e0) & (y0 <= n1) & (y1 >= n0))
                    if len(hit):
                        g = SK.geometry(item); at = {v.tag.split('}')[-1]: v.text for v in item if v.text and v.text.strip()}
                        lid = next((v.text for v in item.iter() if v.tag.endswith('}lokalId')), ''); date = max(date, at.get('datauttaksdato', ''))
                        at = {k: at[k] for k in ('dybde', 'minimumsdybde', 'maksimumsdybde') if k in at}
                        for i in hit:
                            # (a drying area whole: its edge is the chart's zero, and a cut edge would be one that is not there)
                            c = g if kind == 'Tørrfall' or g.geom_type == 'Point' else shapely.clip_by_rect(g, x0[i], y0[i], x1[i], y1[i])
                            if not c.is_empty and (kind != 'Tørrfall' or c.intersects(shapely.box(x0[i], y0[i], x1[i], y1[i]))): out[ids[i]].append((kind, lid, shapely.to_wkb(c), at))
                root.clear()   # (the members read so far go: a county is up to 2 GB)
    (d / 'kutt').mkdir(exist_ok=True); pickle.dump({'fylke': name, 'dato': date, 'v': dict(out)}, open(d / 'kutt' / (code + '.pkl'), 'wb'))
    mb = path.stat().st_size / 1e6
    if not keep: path.unlink()
    return '%s %s: %d objekter, %d steder, %.0f MB, uttak %s, %.0f s' % (code, name, seen, len(out), mb, date[:10], time.time() - t0)


def hent(d, only, keep, jobs):
    import requests
    A = [a for a in requests.get(CFG['nedlasting'] + '/codelists/area/' + CFG['uuid'], timeout=60).json() if a['type'] == 'fylke']
    if only: A = [a for a in A if a['code'] in only]
    W = {k: (q['e'], q['n']) for k, q in places(d).items()}
    with ProcessPoolExecutor(jobs) as ex:
        for line in ex.map(county, [(d, a['code'], a['name'], W, keep) for a in A]): print(line, flush=True)


# ---- the grids ----
def cut(d, want=None):
    """Per place, the chart's features from every county, each once."""
    out, date = {}, {}
    for f in sorted((d / 'kutt').glob('*.pkl')):
        J = pickle.load(open(f, 'rb'))
        if J['v']: date[J['fylke']] = J['dato']
        for k, v in J['v'].items():
            if want is None or k in want: out.setdefault(k, {}).update({(kind, lid, g): at for kind, lid, g, at in v})
    return out, date


def features(raw):
    F = defaultdict(list)
    for (kind, _, g), at in raw.items(): F['KaiBrygge' if kind in QUAYS else kind].append((shapely.from_wkb(g), at))
    return F


def soundings(F): return sorted({(g.x, g.y, float(t['dybde'])) for name in ('Dybdepunkt', 'Grunne') for g, t in F[name] if 'dybde' in t})


def rocks(F): return [(g.x, g.y, 0.) for g, _ in F['Skjær']]   # (a rock in the surface or that dries: no more than the chart's zero)


def known(F, zc, snd):
    """How far a point is from the nearest number the chart gives (a curve, a sounding, a drying area's edge)."""
    from scipy.spatial import cKDTree
    P = [q for name in ('Dybdekurve', 'Tørrfall') for g, _ in F[name] for q in SK.verts(g)] + [s[:2] for s in snd]
    T = cKDTree(P) if P else None
    return lambda x, y: T.query(np.c_[np.ravel(x), np.ravel(y)])[0].reshape(np.shape(x)) if T else np.full(np.shape(x), 1e9)


def sure(lo, hi, dist): return (hi - lo <= np.maximum(NARROW, lo)) | (dist <= NEAR)


def pack(Z, K):
    """What the game would fetch for a place: 0.2 m steps from 5 m over chart datum down to 46 m (255: 46 m or deeper; 0: no depth there),
    then the marks, squeezed."""
    return zlib.compress(np.nan_to_num(np.clip(np.round((Z + 5) / .2), 1, 255), nan=0).astype(np.uint8).tobytes() + K.tobytes(), 9)


def hull(q):
    """Points under a boat at her berth, in the chart's east and north, and how far each is out from her middle line."""
    s, c = np.sin(q['hd']), np.cos(q['hd']); f = np.arange(-q['L'] / 2 + 1, q['L'] / 2 - .99, 2.); a = np.linspace(-q['B'] / 2, q['B'] / 2, 3); f, a = (v.ravel() for v in np.meshgrid(f, a))
    return q['x'] + f * s + a * c - 250000, 8050000 - (q['z'] - f * c + a * s)


def cell(Z, e, n, x, y):
    j, i = np.floor((np.asarray(x) - e + HALF) / CELL).astype(int), np.floor((n + HALF - np.asarray(y)) / CELL).astype(int)
    ok = (i >= 0) & (j >= 0) & (i < N) & (j < N); out = np.full(np.shape(x), np.nan); out[ok] = Z[i[ok], j[ok]]; return out


def one(a):
    d, k, q, raw = a; from_ = time.time(); F = features(raw); e, n, zc = q['e'], q['n'], q['zc']; r = {'lodd': 0, 'sjekk': 0}
    if not F['Dybdeareal']: return k, {**r, 'tomt': True}
    snd = soundings(F); inside = [s for s in snd if abs(s[0] - e) < HALF and abs(s[1] - n) < HALF]
    test = [s for s in inside if s[2] > 0][::3]; T = set(test); rest = [s for s in snd if s not in T]
    X, Y = SK.cells(e, n); rock = rocks(F)
    # the soundings kept out: the depth between the others there, and how near the nearest number of the chart was
    rows = []
    if test:
        from scipy.spatial import cKDTree
        x, y, t = (np.array(v) for v in zip(*test)); lo, hi = SK.interval(F, x, y, zc); new = np.clip(SK.surface(F, zc, rest + rock)(x, y), lo, hi)
        C = [p for name in ('Kystkontur', 'KaiBrygge', 'Molo') for g, _ in F[name] for p in SK.verts(g)]
        land = cKDTree(C).query(np.c_[x, y])[0] if C else np.full(len(x), 1e9); near = known(F, zc, rest)(x, y)
        rows = [dict(e=x[i], n=y[i], lodd=t[i], sjokart=None if np.isnan(new[i]) else round(float(new[i]), 2), land=round(float(land[i]), 1), kaia=round(float(np.hypot(x[i] - e, y[i] - n)), 1),
                     lo=None if np.isnan(lo[i]) else lo[i], hi=None if np.isnan(hi[i]) else hi[i], kjent=round(float(near[i]), 1)) for i in range(len(x))]
    write(d / 'lodd' / (k + '.json'), rows)
    # the grid itself, from all of them
    Z = SK.surface(F, zc, snd + rock)(X, Y); lo, hi = SK.interval(F, X, Y, zc); Z = np.clip(Z, lo, hi); K = np.zeros(X.shape, np.uint8); wet = ~np.isnan(Z)
    # (a shoal or a rock that stands in a deeper area of the chart: the cell it is in is no deeper than it is, whatever the area says)
    reef = np.zeros(X.shape, bool)
    for x, y, t in snd + rock:
        i, j = int((n + HALF - y) // CELL), int((x - e + HALF) // CELL)
        if 0 <= i < N and 0 <= j < N and wet[i, j] and Z[i, j] > t: Z[i, j] = t; reef[i, j] = t <= 0
    dist = known(F, zc, snd)(X, Y); K[wet] = np.where(sure(lo, hi, dist), SURE, LOOSE)[wet]; K[wet & (hi <= 0) | reef] = DRY
    land = np.zeros(X.shape, bool)
    for g, _ in F['Landareal']: land |= shapely.contains_xy(g, X, Y)
    K[~wet & ~land] = BLANK
    for g, _ in F['IkkeKartlagtSjømåltOmr']: K[~land & shapely.contains_xy(g, X, Y) & ~(K == SURE)] = BLANK
    # (a place on innseiling.json's «usikre», step 289: its quay stays where only cells the chart is not sure of say it is too shallow, Jonas
    # 22.12.2026, so there such a cell has what its interval on the chart has room for, 5 m at most)
    if k in UNSURE: Z = np.where(K == LOOSE, np.fmax(Z, np.fmin(hi, 5.)), Z)
    best = SK.way_in(Z, CELL); P = pack(Z, K); (d / 'sjokart').mkdir(exist_ok=True); (d / 'sjokart' / (k + '.bin')).write_bytes(P)
    np.savez_compressed(d / 'sjokart' / (k + '.npz'), z=np.where(np.isnan(Z), -32768, np.round(np.nan_to_num(Z) * 10)).astype(np.int16), k=K)
    # the berth: what the chart knows within 100 m, and the real quays with the deepest way in to each
    be, bn = q['x'] - 250000, 8050000 - q['z']; R = np.hypot(X - be, Y - bn); w = R <= 100; W = w & (K != LAND)
    r.update(lodd=len(inside), sjekk=len(test), kB=round(len(P) / 1024, 1), lodd100=sum(1 for s in snd if np.hypot(s[0] - be, s[1] - bn) <= 100), hav100=int(W.sum()),
             usikker100=round(float((K[W] == LOOSE).mean()), 2) if W.any() else None, torr100=round(float((K[W] == DRY).mean()), 2) if W.any() else None, blank100=round(float((K[W] == BLANK).mean()), 2) if W.any() else None)
    iv = defaultdict(int)
    for u, v in zip(lo[w & wet], hi[w & wet]): iv[(float(u), float(v))] += 1
    r['intervall'] = ['%g–%g' % i if i[1] > 0 else 'tørrfall' for i, _ in sorted(iv.items(), key=lambda v: -v[1])[:3]]
    quays = []
    for g, _ in F['KaiBrygge']:
        for p in getattr(g, 'geoms', [g]):
            if p.geom_type != 'LineString' or p.length < 5: continue
            for x, y in p.segmentize(CELL).coords:
                if abs(x - e) > HALF - 15 or abs(y - n) > HALF - 15: continue
                i, j = int((n + HALF - y) / CELL), int((x - e + HALF) / CELL); b = best[max(0, i - 3):i + 4, max(0, j - 3):j + 4].max()
                quays.append((float(np.hypot(x - be, y - bn)), float(b), round(p.length), x, y))
    r['kaier'] = fronts(F, Z, K, e, n)
    quays.sort(); r['kai'] = None if not quays else {'m': round(quays[0][0]), 'dyp': dep(quays[0][1])}
    r['bater'] = {}
    for t, b in q['bater'].items():
        x, y = hull(b); z = cell(Z, e, n, x, y); on = float(np.isnan(z).mean()); v = {'T': b['T'], 'L': round(b['L'], 1), 'land': round(on, 2), 'ved': dep(float(np.nanmin(z))) if on < 1 else None,
            'inn': dep(SK.neck(Z, ((n + HALF - (8050000 - b['z'])) / CELL - .5, (b['x'] - 250000 - e + HALF) / CELL - .5), CELL, best))}
        if b.get('grense'): v['grense'] = True
        good = next((u for u in quays if u[1] >= b['T'] and u[2] >= b['L']), None); v['kai'] = None if not good else {'m': round(good[0]), 'dyp': dep(good[1]), 'lengde': good[2], 'x': round(good[3] + 250000), 'z': round(8050000 - good[4])}
        r['bater'][t] = v
    r['s'] = round(time.time() - from_, 1); return k, r


def fronts(F, Z, K, e, n):
    """The real quays the chart has in the window, as fronts a boat can lie along (step 289, tools/steder/kaiflytt.py): the quay lines joined
    and cut where they bend, and per straight run of 8 m and more the side(s) with water. In the game's metres and the game's order:
    [x, z (the middle), a (the way out to sea, rad: cos east, sin south), length, the least depth 1-6 m out along it, the middle depth there, the share
    of it the chart is sure of]. Depths under chart datum; the ends of a run (a metre) are left out."""
    L = [p for g, _ in F['KaiBrygge'] for p in getattr(g, 'geoms', [g]) if p.geom_type == 'LineString' and p.length > 0]
    if not L: return []
    m = shapely.line_merge(shapely.union_all(L)); out = []
    for p in getattr(m, 'geoms', [m]):
        c = np.array(p.simplify(1.).coords)
        for a, b in zip(c[:-1], c[1:]):
            d = b - a; l = float(np.hypot(*d)); mid = (a + b) / 2
            if l < 8 or max(abs(mid[0] - e), abs(mid[1] - n)) > HALF - 20: continue
            d /= l; s = np.arange(-l / 2 + 1, l / 2 - .99, 2.5)
            for w in (np.array([-d[1], d[0]]), np.array([d[1], -d[0]])):
                q = mid + s[:, None, None] * d + np.array([1.5, 3.5, 6.])[None, :, None] * w; z = cell(Z, e, n, q[..., 0], q[..., 1]); wet = ~np.isnan(z)
                if wet[:, 2].mean() < .7 or wet.mean() < .5: continue
                k = cell(K.astype(float), e, n, q[..., 0], q[..., 1]); out.append([round(mid[0] + 250000, 1), round(8050000 - mid[1], 1), round(float(np.arctan2(-w[1], w[0]) % (2 * np.pi)), 3), round(l, 1),
                    round(float(np.nanmin(z)), 1), round(float(np.nanmedian(z)), 1), round(float((k[wet] == SURE).mean()), 2)])
    return sorted(out, key=lambda v: np.hypot(v[0] - 250000 - e, 8050000 - v[1] - n))


def dep(v): return None if not np.isfinite(v) or v < -20 else round(v, 1)


def lag(d, only, jobs):
    P = places(d); raw, date = cut(d, only); out = {}
    if only: P = {k: v for k, v in P.items() if k in only}
    with ProcessPoolExecutor(jobs) as ex:
        for k, r in ex.map(one, [(d, k, P[k], raw.get(k, {})) for k in P]): out[k] = r
    if only and (d / 'havner.json').exists(): J = read(d / 'havner.json'); out = {**J['v'], **out}; date = {**J['uttak'], **date}   # (--sted: only those are made again)
    write(d / 'havner.json', {'uttak': date, 'v': out}); print('lag', len(out), 'steder, uten kart:', [k for k, r in out.items() if r.get('tomt')], flush=True)


# ---- the report ----
def num(v, d=1): return '–' if v is None else (('%.' + str(d) + 'f') % v).replace('.', ',')


def err(R, w):
    """The error at soundings (metres): the middle, and the share more than 2 m deeper than sounded; land in the game counts as 2 m dry, as sjoekart.report has it."""
    if not R: return None, None
    d = np.array([(-2. if r[w] is None else r[w]) - r['lodd'] for r in R]); return float(np.median(np.abs(d))), round(100 * float(np.mean(d > 2)))


def overlap(d, P):
    """Two windows over the same water: how many of the cells they share have not the same depth (more than 0.2 m apart), and how many pairs there are."""
    ids = [k for k in P if (d / 'sjokart' / (k + '.npz')).exists()]; pairs = same = apart = 0
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            dx, dy = round((P[b]['e'] - P[a]['e']) / CELL), round((P[b]['n'] - P[a]['n']) / CELL)
            if abs(dx) >= N or abs(dy) >= N: continue
            A, B = (np.load(d / 'sjokart' / (k + '.npz'))['z'] for k in (a, b)); r0, r1, c0, c1 = max(0, -dy), min(N, N - dy), max(0, dx), min(N, N + dx)
            u, v = A[r0:r1, c0:c1], B[r0 + dy:r1 + dy, c0 - dx:c1 - dx]; pairs += 1; same += u.size; apart += int((np.abs(u.astype(int) - v) > 2).sum())
    return pairs, same, apart


def thin(h):
    """Why the chart is too thin at a place, or None: too little said round the quay (100 m), or too few soundings to measure it by."""
    if h.get('tomt'): return 'sjøkartet har ingen dybder her'
    why = []; iv = ' og '.join('«%s m»' % v.replace('.', ',') for v in h['intervall'][:1] if v != 'tørrfall')
    if (h['blank100'] or 0) >= .33: why.append('ikke kartlagt ved kaia')
    if (h['usikker100'] or 0) >= .33: why.append('bare %s ved kaia, %s' % (iv or 'et intervall', 'ingen lodd innen 100 m' if not h['lodd100'] else '%d lodd innen 100 m' % h['lodd100']))
    if h['prov'] < 3: why.append('for få lodd til å måle avviket (%d)' % h['prov'])
    return '; '.join(why) or None


def berth(h, zc):
    """The boats a place takes that do not float at its berth, or on the way in, by the chart: at the lowest tide, and at mean water too."""
    out = {'fjare': [], 'middel': [], 'land': []}
    for t, b in h.get('bater', {}).items():
        if b['land'] >= .5: out['land'].append(t)
        dep = min(v if v is not None else -9 for v in (b['ved'], b['inn']))
        if b['land'] >= .5 or dep < b['T']: out['fjare'].append(t)
        if b['land'] >= .5 or dep + zc < b['T']: out['middel'].append(t)
    return out


def floats(d, k, q, b):
    """Whether she floats at her berth as the game reads the grid: a cell of the chart's own quay or its edge under her side has the depth just
    outside it, up to 10 m straight out (07-harbours.js quayFoot), and where the chart is blank the game keeps its own depths."""
    w = np.load(d / 'sjokart' / (k + '.npz')); Z = np.where(w['z'] == -32768, np.nan, w['z'] / 10.); K = w['k'].astype(float); s, c = np.sin(b['hd']), np.cos(b['hd']); x, y = hull(b); best = None
    for side in (1, -1):
        out = lambda m: (x + side * m * c, y - side * m * s)
        if (cell(K, q['e'], q['n'], *out(10)) == BLANK).mean() > .5: return True
        D = np.array([cell(Z, q['e'], q['n'], *out(m)) for m in (0, 5, 10)]); v = np.where(D[0] >= b['T'], D[0], np.fmax(D[1], D[2])); best = max(best or -9, float(np.nanmin(np.nan_to_num(v, nan=-9.))))
    return best >= b['T']


def rapport(d):
    P = places(d); J = read(d / 'havner.json'); H = J['v']; G = {}
    for f in sorted(d.glob('spill-*.json')): G.update(read(f))
    miss = [k for k in P if k not in H]; assert not miss, ('places with no grid', miss[:9])
    rows = []
    for k, h in H.items():
        R = read(d / 'lodd' / (k + '.json')) if (d / 'lodd' / (k + '.json')).exists() else []; g = G.get(k, [])
        assert len(R) == len(g), (k, 'the game has not been asked about every sounding', len(R), len(g))
        for r, v in zip(R, g): r.update(modell50=v[0], spillet=v[1], sted=k); rows.append(r)
        near = [r for r in R if r['land'] < 300]; h['prov'] = len(near)
        for w in ('modell50', 'spillet', 'sjokart'): h[w] = err(near, w)
        h['tynt'] = thin(h); h['grunt'] = berth(h, P[k]['zc'])
    # the manifest beside the grids
    kB = [h['kB'] for h in H.values() if 'kB' in h]; pairs, same, apart = overlap(d, P)
    M = {'kilde': 'Kartverket, Sjøkart – Dybdedata', 'adresse': 'https://kartkatalog.geonorge.no/metadata/' + CFG['uuid'], 'lisens': 'CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)', 'navigering': 'Ikke til navigasjon',
         'laget': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d'), 'uttak': {k: v[:10] for k, v in J['uttak'].items()}, 'verktoy': 'tools/map/sjokart.py', 'rute_m': CELL, 'ruter': [N, N], 'ramme': 'EPSG:25833; e, n er midten av vinduet, første rad er nordligst',
         'npz': 'z: dybde under sjøkartnull i desimeter (int16, -32768 uten dybde, under 0 tørt ved fjære), k: hvor sikker', 'bin': 'zlib: N×N byte dybde (0 uten dybde, ellers (v × 0,2 − 5) m, 255 er 46 m eller dypere), så N×N byte k', 'k': CLASSES, 'smalt_m': NARROW, 'naer_m': NEAR,
         'steder': {k: {**{q: P[k][q] for q in ('navn', 'slag', 'lat', 'lon', 'e', 'n', 'zc')}, **{q: h.get(q) for q in ('kB', 'lodd', 'usikker100', 'torr100', 'tynt')}} for k, h in H.items() if not h.get('tomt')}}
    write(d / 'sjokart' / 'manifest.json', M); write(d / 'havner-ferdig.json', H)
    # the real quays, each once though two windows may hold it: what tools/steder/kaiflytt.py moves the places to
    Q = {tuple(q[:4]): q for h in H.values() for q in h.get('kaier') or []}
    write(d / 'sjokart' / 'kaier.json', {'kilde': M['kilde'], 'lisens': M['lisens'], 'laget': M['laget'], 'felt': 'x, z (midten, spillets meter), a (retningen ut mot sjøen), lengde, grunneste og midterste dybde 1-6 m ut (under sjøkartnull), andelen kartet er sikker på', 'kaier': sorted(Q.values())})
    L = ['# Sjøkartets dybder ved havnene, målt', '', 'Laget av `tools/map/sjokart.py` %s. Kilde: Kartverket, Sjøkart – Dybdedata (CC BY 4.0). Ikke til navigasjon.' % M['laget'], '',
         '%d steder, %d med kart, %d lodd holdt utenfor og brukt som fasit. Avviket er medianen. «For dypt» er andelen lodd der dybden er mer enn 2 m dypere enn loddet.' % (len(H), len(kB), len(rows)), '', '## Avviket etter avstand fra land', '',
         '| Avstand fra land | Lodd | Spillet i dag | Fra sjøkartet | For dypt i dag | For dypt fra sjøkartet |', '|---|---|---|---|---|---|']
    for a, b in ((0, 50), (50, 150), (150, 300), (300, 1e9), (0, 300)):
        R = [r for r in rows if a <= r['land'] < b]; u, v = err(R, 'spillet'), err(R, 'sjokart')
        if R: L.append('| %s | %d | %s m | %s m | %d %% | %d %% |' % ('%g–%g m' % (a, b) if b < 1e9 else 'over 300 m', len(R), num(u[0]), num(v[0]), u[1], v[1]))
    L += ['', '## Hvor sikker', '', '| Ruta sier | Lodd | Fra sjøkartet | For dypt | 50 m-modellen, holdt i kartets intervall | For dypt |', '|---|---|---|---|---|---|']
    for name, want in (('sikker', True), ('usikker', False)):
        R = [r for r in rows if r['lo'] is not None and r['lodd'] < 46 and bool(sure(r['lo'], r['hi'], r['kjent'])) == want]
        for r in R: r['klemt'] = r['lo'] if r['modell50'] is None else min(max(r['modell50'], r['lo']), r['hi'])
        if R: u, v = err(R, 'sjokart'), err(R, 'klemt'); L.append('| %s | %d | %s m | %d %% | %s m | %d %% |' % (name, len(R), num(u[0]), u[1], num(v[0]), v[1]))
    L += ['', '## Vekt', '', 'Ferdig pakket: %s kB per sted (median; %s–%s), %s MB samlet for %d steder.' % (num(float(np.median(kB))), num(min(kB)), num(max(kB)), num(sum(kB) / 1024), len(kB)),
          '', '%d par av vinduer dekker det samme vannet. Av rutene de deler, har %s %% ulik dybde (mer enn 0,2 m).' % (pairs, num(100 * apart / max(1, same), 2))]
    O = sorted(H, key=lambda k: P[k]['lat']); T = [k for k in O if H[k]['tynt']]; nm = lambda k: P[k]['navn']
    L += ['', '## Der kartet er for tynt (%d)' % len(T), '', '| Sted | Grunn |', '|---|---|'] + ['| %s | %s |' % (nm(k), H[k]['tynt']) for k in T]
    B = [k for k in O if H[k]['grunt']['fjare']]; bt = lambda k, ts: ', '.join(ts) if len(ts) < len(H[k]['bater']) else 'alle'
    # (the limits the game has by these depths, src/data/innseiling.json «dybde»: what is too shallow and has none is what is left to do)
    I = read(ROOT / 'src' / 'data' / 'innseiling.json'); lim = lambda k, t: (I.get('dybde') or {}).get(k, {}).get(t) or I['steder'].get(k, {}).get(t)
    left = {k: [t for t in H[k]['grunt']['fjare'] if not lim(k, t) and not floats(d, k, P[k], P[k]['bater'][t])] for k in B}; left = {k: v for k, v in left.items() if v}
    L += ['', '## Kaier på tørrfall eller for grunt vann (%d)' % len(B), '', 'Etter sjøkartet, ved sjøkartnull (fjære sjø). «Ved kaia» er det grunneste under båten som ligger der, «veien inn» det grunneste stedet på beste vei fra kanten av vinduet med 5 m fritt til hver side; begge for den minste båten som er stengt. «Kai i kartet» er avstanden til nærmeste ekte kai, og til nærmeste som er dyp nok og lang nok for den båten.', '',
          '«Uten grense» er båtene spillet slipper inn likevel (`dybde` og `steder` i `src/data/innseiling.json`); en båt med siden inntil kartets egen kai har vannet like utenfor den, som i spillet. For grunt uten grense i spillet: %d steder.' % len(left), '', '| Sted | Stengt ved fjære | Uten grense | Også ved middelvann | Ved kaia | Veien inn | Kai i kartet | Dyp nok |', '|---|---|---|---|---|---|---|---|']
    for k in B:
        h = H[k]; g = h['grunt']; t = min(g['fjare'], key=lambda t: (h['bater'][t]['T'], h['bater'][t]['L'])); b = h['bater'][t]; big = b['kai']
        L.append('| %s%s | %s | %s | %s | %s | %s | %s | %s |' % (nm(k), ' (usikkert)' if h['tynt'] else '', bt(k, g['fjare']), ', '.join(left.get(k, [])) or '–', bt(k, g['middel']) or '–', 'land i kartet' if b['land'] >= .5 else 'tørt' if b['ved'] <= 0 else num(b['ved']) + ' m',
                 'stengt' if b['inn'] is None else 'tørt' if b['inn'] <= 0 else num(b['inn']) + ' m', '%d m' % h['kai']['m'] if h['kai'] else 'ingen', '%d m unna, %s m dyp' % (big['m'], num(big['dyp'])) if big else 'ingen innen 900 m'))
    L += ['', '## Alle stedene', '', 'Lodd nærmere land enn 300 m, holdt utenfor ruta.', '', '| Sted | Lodd | Spillet i dag | For dypt | Fra sjøkartet | For dypt | kB |', '|---|---|---|---|---|---|---|']
    for k in O:
        h = H[k]
        if h.get('tomt'): L.append('| %s | – | – | – | – | – | – |' % nm(k)); continue
        u, v = h['spillet'], h['sjokart']; L.append('| %s | %d | %s | %s | %s | %s | %s |' % (nm(k), h['prov'], num(u[0]) + (' m' if h['prov'] else ''), '–' if u[1] is None else '%d %%' % u[1], num(v[0]) + (' m' if h['prov'] else ''), '–' if v[1] is None else '%d %%' % v[1], num(h['kB'])))
    (d / 'rapport.md').write_text('\n'.join(L) + '\n', encoding='utf-8'); print('\n'.join(L[:40])); print('tynne %d, grunne %d, rapport.md %d kB' % (len(T), len(B), (d / 'rapport.md').stat().st_size // 1024))


# ---- the eleven of the plan, from the county files ----
def prove(d, gml):
    """The plan's eleven windows cut out of the county files as the service cuts them (whole features, no margin), held against the
    service's own answer from tools/autonav/sjoekart.py --fetch: the same soundings kept out, the median error may differ 0.1 m at most.
    The two write the same sounding some millimetres apart, so one is kept out by its place, not by its numbers."""
    W = {k: (x - 250000, 8050000 - z) for k, (x, z, _) in SK.PLACES.items()}; zc = {k: min(places(d).values(), key=lambda q: np.hypot(q['x'] - x, q['z'] - z))['zc'] for k, (x, z, _) in SK.PLACES.items()}
    from scipy.spatial import cKDTree
    raw, _ = cut(d); P = places(d); bad = 0; tot = []
    for k, (e, n) in W.items():
        near = [i for i, q in P.items() if np.hypot(q['e'] - e, q['n'] - n) < MARGIN]   # (the place's own window holds the plan's, but for the metres between their middles)
        if not near or near[0] not in raw: print('FEIL', k, 'has no place in the game here'); bad += 1; continue
        A = features(raw[near[0]]); _, B = SK.parse((gml / (k + '.gml')).read_bytes()); box = shapely.box(e - HALF, n - HALF, e + HALF, n + HALF); D = {}
        for w, F in (('tjenesten', B), ('fylket', A)):
            snd = [s for s in soundings(F) if abs(s[0] - e) < HALF and abs(s[1] - n) < HALF]; D[w] = (snd, F, {q: round(sum(shapely.intersection(g, box).length for g, _ in F[q])) for q in ('Dybdekurve', 'Kystkontur', 'KaiBrygge')})
        test = [s for s in soundings(B) if s in set(D['tjenesten'][0]) and s[2] > 0][::3]; T = np.array(test); near_test = cKDTree(T[:, :2]); er = {}
        for w, (snd, F, _) in D.items():
            Q = soundings(F); far = near_test.query([s[:2] for s in Q])[0] > 1; out = len(Q) - int(far.sum())
            if out < len(T): raise SystemExit('%s: %d of %d soundings kept out of %s' % (k, out, len(T), w))
            er[w] = np.abs(SK.surface(F, zc[k], [s for s, f in zip(Q, far) if f])(T[:, 0], T[:, 1]) - T[:, 2])
        m = {w: round(float(np.median(v)), 2) for w, v in er.items()}; tot.append(er); ok = abs(m['tjenesten'] - m['fylket']) <= .1; bad += not ok
        print('OK  ' if ok else 'FEIL', k, 'lodd', len(D['tjenesten'][0]), len(D['fylket'][0]), 'avvik', m, 'meter', D['tjenesten'][2], D['fylket'][2], flush=True)
    m = {w: round(float(np.median(np.concatenate([v[w] for v in tot]))), 2) for w in ('tjenesten', 'fylket')}
    print('alle', m); sys.exit(1 if bad else 0)


# ---- the picture: the chart as it is, and the grid drawn from it ----
def bilde(d, ids, out, r=350):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.colors import BoundaryNorm, ListedColormap
    from matplotlib.patches import Patch
    P = places(d); raw, _ = cut(d, set(ids)); out.mkdir(parents=True, exist_ok=True)
    lev, col = [-99, 0, 2, 5, 10, 20, 9999], ['#a8c686', '#4f9fd4', '#83bfe6', '#b5dbf2', '#dceefa', '#ffffff']; names = ['Tørt ved fjære sjø', '0–2 m', '2–5 m', '5–10 m', '10–20 m', 'Over 20 m']
    def fill(ax, g, c):
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type != 'Polygon': continue
            from matplotlib.path import Path as MP; from matplotlib.patches import PathPatch
            V, C = [], []
            for ring in [q.exterior, *q.interiors]: xy = np.asarray(ring.coords); V.append(xy); C += [MP.MOVETO] + [MP.LINETO] * (len(xy) - 2) + [MP.CLOSEPOLY]
            ax.add_patch(PathPatch(MP(np.concatenate(V), C), fc=c, ec='none'))
    for k in ids:
        q = P[k]; F = features(raw[k]); e, n = q['e'], q['n']; J = np.load(d / 'sjokart' / (k + '.npz')); Z = np.where(J['z'] == -32768, np.nan, J['z'] / 10); K = J['k']; box = shapely.box(e - r, n - r, e + r, n + r)
        fig, ax = plt.subplots(1, 2, figsize=(15, 8.6), layout='constrained')
        for x, t in ((ax[0], 'Sjøkartet: kurver, lodd, tørrfall og kaier'), (ax[1], 'Ruta på 5 m (skravert: usikker dybde)')):
            x.set_facecolor('#e8d9a8'); x.set_xlim(e - r, e + r); x.set_ylim(n - r, n + r); x.set_aspect('equal'); x.set_xticks([]); x.set_yticks([]); x.set_title(t, fontsize=17)
        for g, a in F['Dybdeareal']: fill(ax[0], g, col[int(np.searchsorted(lev, float(a['maksimumsdybde']), 'left')) - 1])
        for g, _ in F['Tørrfall']: fill(ax[0], g, col[0])
        for g, a in F['Dybdekurve']:
            for v in getattr(g, 'geoms', [g]):
                if v.geom_type == 'LineString': ax[0].plot(*v.xy, color='#2b5d86', lw=.8)
        for x, y, v in soundings(F):
            if box.contains(shapely.Point(x, y)): ax[0].text(x, y, ('%.1f' % v if v < 20 else '%.0f' % v).replace('.', ',').replace(',0', ''), fontsize=8, ha='center', va='center', color='#111')
        for g, _ in F['Skjær']: ax[0].plot(g.x, g.y, '+', color='#b00', ms=8, mew=1.5)
        cm = ListedColormap(col); cm.set_bad('#e8d9a8'); ext = (e - HALF, e + HALF, n - HALF, n + HALF); ax[1].imshow(Z, cmap=cm, norm=BoundaryNorm(lev, cm.N), extent=ext, interpolation='nearest')
        X, Y = SK.cells(e, n); plt.rcParams['hatch.linewidth'] = .6
        if (K == LOOSE).any(): ax[1].contourf(X, Y, (K == LOOSE).astype(float), levels=[.5, 1.5], colors='none', hatches=['///'])
        for x in ax:
            for g, _ in F['KaiBrygge']:
                for v in getattr(g, 'geoms', [g]):
                    if v.geom_type == 'LineString': x.plot(*v.xy, color='k', lw=2)
            x.set_xlim(e - r, e + r); x.set_ylim(n - r, n + r); x.plot([q['x'] - 250000], [8050000 - q['z']], 'o', color='#d5008f', ms=9, mec='w')
        fig.suptitle('%s (%s)' % (q['navn'], q['slag']), fontsize=20)
        fig.legend(handles=[Patch(color='#e8d9a8', label='Land')] + [Patch(fc=c, ec='#889', label=t) for c, t in zip(col, names)] + [plt.Line2D([], [], color='k', lw=2, label='Kai i kartet'), plt.Line2D([], [], color='#b00', marker='+', ls='', ms=9, label='Skjær'), plt.Line2D([], [], color='#d5008f', marker='o', ls='', ms=9, label='Båten i spillet')], loc='outside lower center', ncols=5, fontsize=13, frameon=False)
        fig.savefig(out / ('dybde-%s.png' % k), dpi=100); plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', choices=['steder', 'hent', 'lag', 'spill', 'rapport', 'prove', 'bilde']); ap.add_argument('dir', type=Path); ap.add_argument('gml', type=Path, nargs='?', help='prove: the GML files; bilde: where the pictures go')
    ap.add_argument('--dele', default='1/1'); ap.add_argument('--fylke'); ap.add_argument('--sted'); ap.add_argument('--behold', action='store_true', help='keep the county files'); ap.add_argument('--jobber', type=int, default=os.cpu_count())
    a = ap.parse_args(); a.dir = a.dir.resolve(); a.dir.mkdir(parents=True, exist_ok=True); part = [int(v) for v in a.dele.split('/')]; only = set(a.sted.split(',')) if a.sted else None
    if a.what == 'steder': asyncio.run(steder(a.dir, part))
    if a.what == 'hent': hent(a.dir, set(a.fylke.split(',')) if a.fylke else None, a.behold, a.jobber)
    if a.what == 'lag': lag(a.dir, only, a.jobber)
    if a.what == 'spill': asyncio.run(spill(a.dir, part))
    if a.what == 'rapport': rapport(a.dir)
    if a.what == 'prove': prove(a.dir, a.gml)
    if a.what == 'bilde': bilde(a.dir, a.sted.split(','), a.gml)


if __name__ == '__main__':
    main()
