# Usage: python3 -I tools/kalibrering/sedler_tral.py fangstdata_2024.csv.zip fangstdata_2025.csv.zip fangstdata_2026.csv.zip
# (the landing notes from register.fiskeridir.no/uttrekk/, fangstdata_YYYY.csv.zip; keep them outside the repo)
# The size of the trawlers' fish in Fiskeridirektoratet's landing notes (steg 32a, H4a of docs/planer/havsteget-h4-tral.md): bottom trawl
# (gear 51, 52, 58) from vessels of 28 m and over, north of 62° N. For cod, haddock and saithe, by main area and quarter: the tonnes with a size grade, the
# share of the kilos in each grade, and the lognormal of round weight that comes nearest the grades (the middle fish by number, kg, and the
# spread of its logarithm), which is what TRW.size in src/js/core/10f-trawl.js is set by. A grade is the weight gutted and headless; round
# weight is that times 1.5, 1.4 and 1.35 (Fiskeridirektoratet's conversion factors, SPECIES uh in the game).
# No name, registration mark, call sign or vessel id is read into the result or printed.
import collections, concurrent.futures, csv, io, math, sys, zipfile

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

# the spreads tried; most of the haddock has the one cut at 0.8 kg, which cannot give both, so its spread is the game's own (SPECIES size)
SD = {'torsk': [i / 100 for i in range(30, 95, 3)], 'hyse': [0.4], 'sei': [i / 100 for i in range(30, 95, 3)]}
cdf = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))
def fit(c, uh, sds):
    # the shares by weight of a lognormal N(mu, s) in number are those of N(mu + s², s); a mesh of candidates, the least squares. Each
    # buyer has his own set of grades, so a cut is asked of the grades it does not leave open («over 2,5 kg» says nothing of 4 kg), a
    # closed grade it goes through split by the logarithm, and weighs by the share of the kilos that answer it
    T, t = [], sum(c.values())
    for x in (0.5, 0.8, 0.9, 1, 1.2, 1.5, 2, 2.3, 2.5, 3, 4, 5, 6, 8):
        u = n = 0
        for (lo, hi), kg in c.items():
            if lo < x and hi >= 99: continue
            lo_ = max(lo, 0.3); n += kg; u += kg if hi <= x else 0 if lo_ >= x else kg * math.log(x / lo_) / math.log(hi / lo_)
        if n > 0.3 * t: T.append((math.log(x * uh), u / n, n / t))
    best = min((sum(w * (cdf((x - math.log(m) - sd * sd) / sd) - f) ** 2 for x, f, w in T), m, sd) for m in [i / 20 for i in range(8, 130)] for sd in sds)
    return best[0] / sum(w for _, _, w in T), best[1], best[2]

def main():
    if len(sys.argv) < 2: sys.exit(__doc__ or 'usage: sedler_tral.py fangstdata_YYYY.csv.zip …')
    G = collections.defaultdict(collections.Counter)
    with concurrent.futures.ProcessPoolExecutor(4) as ex:
        for g in ex.map(read, sys.argv[1:]):
            for k, c in g.items(): G[k].update(c)
    uh = {a: u for a, u in ART.values()}
    for sp in ('torsk', 'hyse', 'sei'):
        tot = collections.Counter(); by = collections.defaultdict(collections.Counter)
        for (a, o, q), c in G.items():
            if a == sp: tot.update(c); by[(o, 0)].update(c); by[(o, q)].update(c); by[('alle', q)].update(c)
        t = sum(tot.values()); e, m, s = fit(tot, uh[sp], SD[sp])
        print(f"{sp}: {t / 1e3:.0f} t with a grade, the middle fish {m:.2f} kg round, spread {s:.2f}; " + ', '.join(f'{lo:g}-{hi:g} kg {100 * x / t:.0f} %' if hi < 99 else f'over {lo:g} kg {100 * x / t:.0f} %' for (lo, hi), x in sorted(tot.items()) if x > 0.02 * t))
        for (o, q), c in sorted(by.items()):
            n = sum(c.values())
            if n > (1.5e6 if q else 2.5e6) or (o == 'alle'):
                e, m, s = fit(c, uh[sp], SD[sp]); print(f"   {o} {OMR.get(o, '')} {'quarter ' + str(q) if q else 'the year'}: {n / 1e3:.0f} t, {m:.2f} kg, {s:.2f} (error {math.sqrt(e):.3f})")

if __name__ == '__main__': main()
