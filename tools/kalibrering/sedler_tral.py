# Usage: python3 -I tools/kalibrering/sedler_tral.py fangstdata_2024.csv.zip fangstdata_2025.csv.zip fangstdata_2026.csv.zip [--ut src/data/tral.json]
# (the landing notes from register.fiskeridir.no/uttrekk/, fangstdata_YYYY.csv.zip; keep them outside the repo)
# The size of the trawlers' fish in Fiskeridirektoratet's landing notes (steg 32a, H4a of docs/planer/havsteget-h4-tral.md): bottom trawl
# (gear 51, 52, 58) from vessels of 28 m and over, north of 62° N. For cod, haddock and saithe, by main area and quarter: the tonnes with a size grade,
# and the fish on the ground that gives the grades: a lognormal of round weight in number (the middle fish, kg, and the spread of its
# logarithm), of which the 55 mm grid keeps a share by the fish's length (SEL). A grade is the weight gutted and headless; round weight is
# that times 1.5, 1.4 and 1.35 (Fiskeridirektoratet's conversion factors, SPECIES uh in the game). The smallest grade is open downwards, so
# the notes say nothing of how many fish are under the minimum size: that share follows from the grid, and is held to at most 8 % (UNDER;
# assumed: § 49 of høstingsforskriften allows 15 % in a haul, so the mean of a quarter lies well under it).
# --ut puts the table in the game's file as sz {species: {area or x: [[middle, spread] by quarter]}} with sel, read by trwSize in
# src/js/core/10f-trawl.js; the rest of the file is tral_tabell.py's.
# No name, registration mark, call sign or vessel id is read into the result or printed.
import collections, concurrent.futures, csv, io, json, math, sys, zipfile
import numpy as np

ART = {'1022': ('torsk', 1.5), '1027': ('hyse', 1.4), '1032': ('sei', 1.35)}
OMR = {'03': 'Øst-Finnmark', '04': 'Vest-Finnmark', '05': 'Røst-Malangsgrunnen', '00': 'Lofoten', '06': 'Helgelandsbanken', '07': 'Storegga-Frøyabanken', '12': 'Nordkappbanken', '13': 'Thor Iversens Bank', '20': 'Bjørnøya', '21': 'Vest-Spitsbergen', '23': 'Hopen', '10': 'Skolpenbanken', '11': 'Midthavsbanken', '15': 'NV Bjørnøya'}

def num(s):
    try: return float(s.replace(',', '.'))
    except Exception: return 0.0

def read(fn):
    G = collections.defaultdict(collections.Counter); zf = zipfile.ZipFile(fn)
    r = csv.reader(io.TextIOWrapper(zf.open(zf.namelist()[0]), encoding='utf-8-sig', errors='replace', newline=''), delimiter=';'); h = next(r); ix = {k: i for i, k in enumerate(h)}
    red, art, lang, kg, omr, mnd, stg, nord = (ix[k] for k in ('Redskap (kode)', 'Art - FDIR (kode)', 'Største lengde', 'Rundvekt', 'Hovedområde (kode)', 'Siste fangstdato', 'Størrelsesgruppering (kode)', 'Nord/sør for 62 grader nord'))
    for row in r:
        if row[red] not in ('51', '52', '58') or num(row[lang]) < 28: continue
        a = ART.get(row[art][:4])
        if not a or row[nord].lower().startswith('s'): continue
        s, m = row[stg], row[mnd][3:5]
        if len(s) == 7 and s[0] in '47' and m.isdigit():
            lo, hi = int(s[1:4]) / 10, int(s[4:]) / 10
            if a[0] == 'hyse' and (lo >= 7 or 7 <= hi < 99): lo, hi = lo / 100, hi if hi > 99 else hi / 100
            G[(a[0], row[omr].zfill(2), (int(m) - 1) // 3 + 1)][(lo, hi)] += num(row[kg])
    return dict(G)

# the length half the fish are kept at, cm, and the range from a quarter to three quarters: cod and haddock with the 55 mm grid as measured at
# sea (Fiskeridirektoratet, reguleringsmøtet juni 2025, sak 1/2025, vedlegg 4, table 3). Saithe is not measured there: the cod's length
# with a narrower range is assumed, which keeps the year's share under 45 cm under the 15 % § 49 allows
SEL = {'torsk': [53.93, 14.36], 'hyse': [46.99, 4.89], 'sei': [54, 8]}
UNDER = 0.08
MIN = {'torsk': 44, 'hyse': 40, 'sei': 45}   # § 47, north of 62° N, cm
SD = {'torsk': [i / 100 for i in range(30, 90, 3)], 'hyse': [0.35, 0.4, 0.45, 0.5], 'sei': [i / 100 for i in range(30, 90, 3)]}   # the spreads tried
W = np.exp(np.linspace(math.log(0.05), math.log(40), 700)); L = (1000 * W / 0.0068) ** (1 / 3.1)   # weight to length: LW0 in core/02-species-gear.js
keep = lambda sp: 1 / (1 + np.exp(-2 * math.log(3) / SEL[sp][1] * (L - SEL[sp][0])))
def fit(c, sp, uh):
    # Each buyer has his own set of grades, so a cut is asked of the grades it does not leave open («over 2,5 kg» says nothing of 4 kg), a
    # closed grade it goes through split by the logarithm, and weighs by the share of the kilos that answer it
    T, t = [], sum(c.values())
    for x in (0.5, 0.8, 0.9, 1, 1.2, 1.5, 2, 2.3, 2.5, 3, 4, 5, 6, 8):
        u = n = 0
        for (lo, hi), kg in c.items():
            if lo < x and hi >= 99: continue
            lo_ = max(lo, 0.3); n += kg; u += kg if hi <= x else 0 if lo_ >= x else kg * math.log(x / lo_) / math.log(hi / lo_)
        if n > 0.3 * t: T.append((x * uh, u / n, n / t))
    ix = [np.searchsorted(W, x) for x, _, _ in T]; f = np.array([a for _, a, _ in T]); w = np.array([a for _, _, a in T]); r = keep(sp); best = (9,)
    im = np.searchsorted(W, 0.0068 * MIN[sp] ** 3.1 / 1000)
    for m in np.exp(np.linspace(math.log(0.3), math.log(5), 60)):
        for sd in SD[sp]:
            n = np.exp(-0.5 * ((np.log(W) - math.log(m)) / sd) ** 2) * r; cw = np.cumsum(n * W); e = float((w * (cw[ix] / cw[-1] - f) ** 2).sum() / w.sum())
            if e >= best[0]: continue
            cn = np.cumsum(n) / n.sum()
            if cn[im] <= UNDER: best = (e, round(float(m), 2), sd, float(cn[im]), float(W[np.searchsorted(cn, 0.5)]))
    return best

def main():
    if len(sys.argv) < 2: sys.exit('usage: sedler_tral.py fangstdata_YYYY.csv.zip … [--ut src/data/tral.json]')
    files, ut = sys.argv[1:], None
    if '--ut' in files: i = files.index('--ut'); ut = files[i + 1]; files = files[:i]
    G = collections.defaultdict(collections.Counter)
    with concurrent.futures.ProcessPoolExecutor(4) as ex:
        for g in ex.map(read, files):
            for k, c in g.items(): G[k].update(c)
    uh = {a: u for a, u in ART.values()}; sz = {}
    for sp in ('torsk', 'hyse', 'sei'):
        by = collections.defaultdict(collections.Counter)
        for (a, o, q), c in G.items():
            if a == sp:
                for k in ((o, 0), (o, q), ('x', q), ('x', 0)): by[k].update(c)
        F = {}
        for (o, q), c in sorted(by.items()):
            n = sum(c.values())
            if n > (1.5e6 if q else 2.5e6) or o == 'x':
                e, m, s, u, md = F[(o, q)] = fit(c, sp, uh[sp]); print(f"{sp} {o} {OMR.get(o, 'all')} {'quarter ' + str(q) if q else 'the year'}: {n / 1e3:.0f} t, on the ground {m:.2f} kg, {s:.2f}; landed middle fish {md:.2f} kg, {100 * u:.0f} % under the minimum (error {math.sqrt(e):.3f})")
        # a quarter with few tonnes takes the area's year
        sz[sp] = {o: [list(F.get((o, q), F[(o, 0)])[1:3]) for q in (1, 2, 3, 4)] for o in sorted({o for o, q in F if (o, 0) in F})}
    if ut:
        d = json.load(open(ut, encoding='utf-8')); d['sz'] = sz; d['sel'] = SEL
        open(ut, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, separators=(',', ':'))); print('sizes to', ut)

if __name__ == '__main__': main()
