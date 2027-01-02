"""The climate along the coast (V1 of the weather plan, 06.10.2026; Jonas: «Vi skal jo ikke ha ekte live-vær, men vi må kunne simulere
været langs hele kysten på en god måte, med variasjoner fra sted til sted»). Not live weather: the average of each month at points along
the coast, which the game's simulated weather varies around (core/03-simulation.js climAt).

For each point of tools/climate/klima.json:
  - the ERA5 reanalysis (Copernicus/ECMWF) for the years in "period": the daily mean air temperature, precipitation, snowfall, the day's
    strongest wind (10 m) and the cloud cover, made into monthly means: t (°C), p (mm a month), snow (cm a month), wmax (m/s), gale (the
    share of days whose strongest wind is a gale, 17.2 m/s or more) and cloud (%)
  - NOAA's daily sea surface temperature (OISST v2.1) for the years in "sst_years", every fourth day, as monthly means (sst, °C); where
    the point's own cell is land, the nearest sea cell within 1.5 degrees

VK1 (29.12.2026, docs/planer/verden.md): both are read from the providers' open copies on AWS, not from Open-Meteo's free API, whose
terms are for non-commercial use only (open-meteo.com/en/terms). The ERA5 copy (s3://openmeteo, CC BY 4.0, registry.opendata.aws/
open-meteo) is the same database the API answers from; ERA5 itself is under the licence to use Copernicus products (any lawful purpose,
with the notice in "src"). OISST is NOAA's (registry.opendata.aws/noaa-cdr-oceanic). No key and no account. Some three minutes.

    python3 tools/climate/fetch.py climate.json           the points; those src/data/climate.json already has are kept as they are
    python3 tools/climate/fetch.py --check [ut.json]      works out the points the game has, and prints how far they are from today's
    python3 tools/climate/fetch.py --kyst skottland       the points of another coast (tools/map/kyster.json, 'klima') into
                                                          tools/climate/kyst-skottland.json, tried on the places between them
"""
import io, json, os, sys, time, concurrent.futures as cf
from datetime import date, timedelta
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, 'klima.json'), encoding='utf-8'))
GAME = os.path.join(HERE, '..', '..', 'src', 'data', 'climate.json')
ERA = 'openmeteo/data/copernicus_era5/'
VARS = ['temperature_2m', 'precipitation', 'snowfall_water_equivalent', 'wind_u_component_10m', 'wind_v_component_10m', 'cloud_cover']
OISST = 'https://noaa-cdr-sea-surface-temp-optimum-interpolation-pds.s3.amazonaws.com/data/v2.1/avhrr/%s/oisst-avhrr-v02r01.%s.nc'
SRC = ('Contains modified Copernicus Climate Change Service information (ERA5), read from the Open-Meteo database on AWS (CC BY 4.0); '
       'neither the European Commission nor ECMWF is responsible for any use of it. Sea surface temperature: NOAA OISST v2.1')
SNOW = 0.7   # cm of new snow for a mm of water, as Open-Meteo's snowfall_sum has it

_R = {}
def _open(v, y):
    import fsspec, omfiles
    if (v, y) not in _R:
        if len(_R) > 6: _R.clear()
        _R[(v, y)] = omfiles.OmFileReader.from_fsspec(fsspec.filesystem('s3', anon=True), ERA + (f'{v}/year_{y}.om' if y else v))
    return _R[(v, y)]
# one variable, one year, at some points: hourly -> daily is done by the caller (the wind needs both components)
def _read(a):
    v, y, cells = a; err = None
    for k in range(5):
        try:
            r = _open(v, y); return v, y, [np.asarray(r.read_array((i, j, slice(0, r.shape[2]))), np.float32) for i, j in cells]
        except Exception as e: err = e; _R.clear(); time.sleep(2 * (k + 1))
    raise SystemExit(f'gave up on {v} {y}: {err!r}')

def cell(lat, lon): return round((lat + 90) * 4), round((lon + 180) * 4) % 1440   # ERA5's quarter degrees, from the south and the date line

def monthly(D, per):
    """The mean over the years of each month's mean (per='mean') or sum (per='sum'); D is {year: the days of the year}"""
    out = []
    for m in range(1, 13):
        a = []
        for y, d in D.items():
            i = (date(y, m, 1) - date(y, 1, 1)).days; j = (date(y + m // 12, m % 12 + 1, 1) - date(y, 1, 1)).days; a.append(d[i:j].sum() if per == 'sum' else d[i:j].mean())
        out.append(round(float(np.mean(a)), 2))
    return out

def era(pts):
    y0, y1 = CFG['period']; Y = range(y0, y1 + 1); cells = [cell(la, lo) for _, la, lo in pts]; X = {}; n = 4
    jobs = [(v, y, cells[k:k + n]) for v in VARS for y in Y for k in range(0, len(cells), n)]; at = [(v, y, k) for v in VARS for y in Y for k in range(0, len(cells), n)]
    with cf.ProcessPoolExecutor(min(48, len(jobs))) as ex:   # they wait for the network, not for the processor
        for (v, y, k), (_, _, a) in zip(at, ex.map(_read, jobs)):
            for d, h in enumerate(a): X[(v, y, k + d)] = h.reshape(-1, 24)
    out = []
    for q in range(len(pts)):
        day = lambda v, f: {y: f(X[(v, y, q)]) for y in Y}; mean = lambda h: h.mean(1); tot = lambda h: h.sum(1)
        w = {y: np.hypot(X[(VARS[3], y, q)], X[(VARS[4], y, q)]).max(1) for y in Y}
        out.append({'t': monthly(day(VARS[0], mean), 'mean'), 'p': monthly(day(VARS[1], tot), 'sum'), 'snow': monthly({y: d * SNOW for y, d in day(VARS[2], tot).items()}, 'sum'),
                    'wmax': monthly(w, 'mean'), 'gale': monthly({y: (d >= 17.2).astype(float) for y, d in w.items()}, 'mean'), 'cloud': monthly(day(VARS[5], mean), 'mean')})
    return out

def sst(pts):
    """Monthly means at the points; under the ice (no value, or ice most of the year) the freezing point of sea water, as before"""
    import requests, netCDF4
    s0, s1 = CFG['sst_years']; S = requests.Session(); S.mount('https://', requests.adapters.HTTPAdapter(pool_maxsize=16))
    days = [d for d in (date(s0, 1, 2) + timedelta(4 * k) for k in range(92 * (s1 - s0 + 1))) if d.year <= s1]
    def get(d):
        for k in range(5):
            try: r = S.get(OISST % (d.strftime('%Y%m'), d.strftime('%Y%m%d')), timeout=90); r.raise_for_status(); return r.content
            except Exception: time.sleep(2 * (k + 1))
        return None
    acc = np.zeros((12, 720, 1440)); num = np.zeros((12, 1, 1)); miss = 0
    with cf.ThreadPoolExecutor(12) as ex:   # fetched side by side, read one at a time (netCDF is not made for threads)
        for d, b in zip(days, ex.map(get, days)):
            if b is None: miss += 1; continue
            with netCDF4.Dataset('oisst', memory=b) as n: acc[d.month - 1] += np.ma.filled(n['sst'][0, 0].astype(np.float32), np.nan); num[d.month - 1] += 1
    if miss > len(days) * 0.02: raise SystemExit(f'OISST: {miss} of {len(days)} days missing')
    M = acc / num; sea = np.isfinite(M).all(0); la = np.arange(720) / 4 - 89.875; lo = np.arange(1440) / 4 + 0.125; out = []
    for name, y, x in pts:
        dx = (lo - x + 180) % 360 - 180; D = np.hypot(la[:, None] - y, dx[None, :] * np.cos(np.radians(y))); D[~sea] = np.inf; i, j = np.unravel_index(np.argmin(D), D.shape)
        if D[i, j] > 1.5: print('  ', name, 'has no sea cell within 1.5 degrees'); out.append(None); continue
        out.append({'sst': [round(max(-1.8, float(v)), 2) for v in M[:, i, j]], 'sstLat': float(la[i]), 'sstLon': round(float((lo[j] + 180) % 360 - 180), 3)})
    return out

def points(pts):
    t = time.time(); E = era(pts); print('ERA5', len(pts), 'points,', round(time.time() - t), 's', flush=True); S = sst(pts); print('with OISST', round(time.time() - t), 's', flush=True)
    return [{'n': n, 'lat': la, 'lon': lo, **e, **(s or {'sst': None})} for (n, la, lo), e, s in zip(pts, E, S)]

def check(dst):
    O = json.load(open(GAME, encoding='utf-8'))['pts']; N = points([(q['n'], q['lat'], q['lon']) for q in O])
    if dst: json.dump(N, open(dst, 'w', encoding='utf-8'), ensure_ascii=False)
    for k, u in (('t', '°C'), ('p', 'mm'), ('snow', 'cm'), ('wmax', 'm/s'), ('gale', ''), ('cloud', '%'), ('sst', '°C')):
        d = np.array([np.abs(np.array(a[k], float) - np.array(b[k], float)) for a, b in zip(O, N) if a.get(k) and b.get(k)]); w = np.unravel_index(np.argmax(d), d.shape)
        print(f'{k:6} median {np.median(d):6.2f}  90 % {np.quantile(d, .9):6.2f}  worst {d.max():6.2f} {u} ({O[w[0]]["n"]}, month {w[1] + 1}: {O[w[0]][k][w[1]]} -> {N[w[0]][k][w[1]]})')

# ---- another coast (VK5 del b, step 348). Its points are at sea, and ERA5 blows harder there than in the cells Norway's points were read
# from before VK1 (Lindesnes in January 7.7 m/s against 10.9), which the game's wind is measured by. So the strongest winds are put on Norway's scale: times the middle of old over new at the
# Norwegian points by the coast, worked out here each time (0.945 on 02.01.2027, 1 % in the game). Everything else is as the source has it. The points are in a file of their
# own, not in the game's: among Norway's they would change the climate in the North Sea.
def spillets(P, key, la, lo):   # a month's series at a place as the game has it: the three nearest points by 1/d2 (core/03-simulation.js climW)
    sys.path.insert(0, os.path.join(HERE, '..', 'map')); import frame
    x, y = frame.to_nat(np.array([p['lon'] for p in P]), np.array([p['lat'] for p in P])); a, b = frame.to_nat(lo, la); d = np.hypot(x - a, y - b); i = np.argsort(d)[:3]; w = 1 / np.maximum(d[i], .01) ** 2
    return sum(q * np.array(P[j][key], float) for j, q in zip(i, w)) / w.sum()
def kyst(k):
    C = json.load(open(os.path.join(HERE, '..', 'map', 'kyster.json'), encoding='utf-8'))['kyster'][k]; G = json.load(open(GAME, encoding='utf-8'))['pts']; ny = [tuple(p) for p in C['klima']]; pr = [tuple(p) for p in C['klimaprover']]
    norge = [(q['n'], q['lat'], q['lon']) for q in G[:19]]   # the first 19 are the coast's (V1); the 13 of H1b R5 are out at sea
    R = points(ny + pr + norge); P, V, N = R[:len(ny)], R[len(ny):len(ny) + len(pr)], R[len(ny) + len(pr):]
    f = float(np.median([np.array(a['wmax']) / np.array(b['wmax']) for a, b in zip(G, N)])); print(f'the wind on the scale of Norway\'s points: times {f:.3f} ({f ** .2:.3f} in the game)')
    for key, u in (('t', '°C'), ('sst', '°C'), ('p', '%'), ('wmax', '%'), ('cloud', '%-points')):
        d = []
        for v in V:
            a, b = spillets(P, key, v['lat'], v['lon']), np.array(v[key], float); d.append(100 * (a / b - 1) if u == '%' else a - b)
        d = np.array(d); w = np.unravel_index(np.abs(d).argmax(), d.shape); print(f'{key:6} between the points, {len(V)} places: typical error {np.median(np.abs(d)):.2f}, 90 % within {np.quantile(np.abs(d), .9):.2f}, the year as a whole {np.abs(d.mean(1)).max():.2f}, worst {d[w]:+.2f} {u} ({V[w[0]]["n"]}, month {w[1] + 1})')
    for q in P: q['wmax'] = [round(v * f, 2) for v in q['wmax']]
    y0, y1 = CFG['period']; s0, s1 = CFG['sst_years']; ut = os.path.join(HERE, f'kyst-{k}.json')
    with open(ut, 'w', encoding='utf-8') as o: json.dump({'made': date.today().isoformat(), 'kyst': k, 'period': [y0, y1], 'sstYears': [s0, s1], 'src': SRC, 'vindskala': round(f, 3), 'pts': P}, o, ensure_ascii=False, separators=(',', ':')); o.write('\n')
    print('wrote', os.path.relpath(ut), len(P), 'points'); return P, V, N

def main(dst):
    y0, y1 = CFG['period']; s0, s1 = CFG['sst_years']
    # the points src/data/climate.json already has, with the same place and period, are kept as they are (H1b R5: a run for new points
    # does not change the old ones)
    old = {}; O = None
    try:
        O = json.load(open(GAME, encoding='utf-8'))
        if O.get('period') == [y0, y1] and O.get('sstYears') == [s0, s1]: old = {(q['n'], q['lat'], q['lon']): q for q in O['pts']}
    except (OSError, ValueError, KeyError): pass
    new = [tuple(p) for p in CFG['points'] if tuple(p) not in old]; got = {(q['n'], q['lat'], q['lon']): q for q in points(new)} if new else {}
    pts = [old.get(tuple(p)) or got[tuple(p)] for p in CFG['points']]
    out = {'made': date.today().isoformat(), 'period': [y0, y1], 'sstYears': [s0, s1], 'src': SRC, 'pts': pts} if new else {**O, 'pts': pts}   # nothing new: the file as it was, without the points taken out of klima.json
    json.dump(out, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('wrote', dst, len(pts), 'points,', len(new), 'new')


if __name__ == '__main__':
    if sys.argv[1:2] == ['--kyst']: kyst(sys.argv[2])
    elif sys.argv[1:2] == ['--check']: check(sys.argv[2] if len(sys.argv) > 2 else None)
    else: main(sys.argv[1] if len(sys.argv) > 1 else 'climate.json')
