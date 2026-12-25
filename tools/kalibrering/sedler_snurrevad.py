# Usage: python3 -I tools/kalibrering/sedler_snurrevad.py fangstdata_2023.csv.zip … fangstdata_2026.csv.zip [--dager days.json]
# (the landing notes from register.fiskeridir.no/uttrekk/, fangstdata_YYYY.csv.zip; keep them outside the repo)
# The Danish seine (gear 61) in Fiskeridirektoratet's landing notes, vessels under 28 m (steg 279, SN2 of docs/planer/snurrevad.md). A day
# is what one vessel landed with the seine on one date. Prints, by length, the kilos a day month by month and the species, and for cod,
# haddock and saithe the share of the kilos in each size grade (kg gutted and headless), February to April and the rest of the year.
# --dager writes one line a day for tools/kalibrering/snurrevad_fangst.mjs: length, month, a running number for the vessel, the middle of
# the location, kg, the kilos of the species the game has, kg by species.
# No name, registration mark, call sign or vessel id is printed or written.
import collections, concurrent.futures, csv, io, json, re, sys, zipfile

def num(s):
    try: return float(s.replace(',', '.'))
    except Exception: return 0.0

def q(xs, p): xs = sorted(xs); return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else float('nan')

# the species the game has (not the flatfish, the wolffish and the skates)
I_SPILLET = re.compile(r'(orsk|yse)$|^(Sei|Lyr|Lange|Brosme|Kveite|Blåkveite)$|uer', re.I)

def read(fn):
    D, G = {}, collections.defaultdict(collections.Counter)
    zf = zipfile.ZipFile(fn); r = csv.reader(io.TextIOWrapper(zf.open(zf.namelist()[0]), encoding='utf-8-sig', errors='replace', newline=''), delimiter=';'); h = next(r); ix = {k: i for i, k in enumerate(h)}
    for row in r:
        if row[ix['Redskap (kode)']] != '61': continue
        g = lambda k: row[ix[k]]
        L, kg, m, sp = num(g('Største lengde')), num(g('Rundvekt')), int(num(g('Landingsmåned (kode)'))), g('Art - FDIR')
        if not 0 < L < 28: continue
        v = D.setdefault((g('Fartøy ID') or g('Registreringsmerke (seddel)'), g('Landingsdato')), {'len': L, 'f': 0, 'm': m, 'la': num(g('Lat (lokasjon)')), 'lo': num(g('Lon (lokasjon)')), 'kg': 0.0, 'inn': 0.0, 'sp': collections.Counter()})
        v['kg'] += kg; v['sp'][sp] += kg; v['inn'] += kg if I_SPILLET.search(sp) else 0
        # (a grade is 4LLLUUU: the lower and upper weight in hectograms, gutted and headless; some of the haddock's are in grams: 700980)
        s = g('Størrelsesgruppering (kode)')
        if len(s) == 7 and s[0] in '47':
            lo, hi = int(s[1:4]) / 10, int(s[4:]) / 10
            if 'yse' in sp and (lo >= 7 or 7 <= hi < 99): lo, hi = lo / 100, hi if hi > 99 else hi / 100
            G[(sp, 2 <= m <= 4)][(lo, hi)] += kg
    return D, dict(G)

def main():
    a = sys.argv[1:]; out = None
    if '--dager' in a: i = a.index('--dager'); out = a[i + 1]; del a[i:i + 2]
    if not a: sys.exit('usage: sedler_snurrevad.py fangstdata_YYYY.csv.zip … [--dager days.json]')
    D, G = {}, collections.defaultdict(collections.Counter)
    with concurrent.futures.ProcessPoolExecutor(4) as ex:
        for d, g in ex.map(read, a):
            for k, v in d.items():   # (a few days about New Year stand in two years' files, a part in each)
                if k in D: D[k]['kg'] += v['kg']; D[k]['inn'] += v['inn']; D[k]['sp'].update(v['sp'])
                else: D[k] = v
            for k, c in g.items(): G[k].update(c)
    A = list(D.values()); print(f'{len(A)} days with the seine')
    for lab, lo, hi in (('under 11 m', 0, 11), ('11-15 m', 11, 15), ('15-21 m', 15, 21), ('21-28 m', 21, 28)):
        S = [v for v in A if lo <= v['len'] < hi]
        if not S: continue
        sp = collections.Counter()
        for v in S: sp.update(v['sp'])
        t = sum(sp.values()); print(f"{lab}: {len(S)} days, mean length {sum(v['len'] for v in S) / len(S):.1f} m; " + ', '.join(f'{k} {100 * x / t:.0f} %' for k, x in sp.most_common(6)))
        for m in range(1, 13):
            k = [v['kg'] for v in S if v['m'] == m]
            if k: print(f'   month {m}: {len(k)} days, kg a day p50/90 {q(k, .5):.0f}/{q(k, .9):.0f}')
    for (sp, vinter), c in sorted(G.items()):
        t = sum(c.values())
        if t > 1e5 and any(x in sp for x in ('orsk', 'yse', 'ei')): print(f"{sp}, {'February-April' if vinter else 'the rest of the year'}, {t / 1000:.0f} t: " + ', '.join(f'{lo:g}-{hi:g} kg {100 * x / t:.0f} %' if hi < 99 else f'{lo:g} kg and up {100 * x / t:.0f} %' for (lo, hi), x in sorted(c.items()) if x > t * .01))
    # (f: a running number for the vessel, so that days of the same boat can be told as such; never a name or a mark)
    fnr = {}
    for (f, _), v in D.items(): v['f'] = fnr.setdefault(f, len(fnr))
    if out: json.dump(A, open(out, 'w'), separators=(',', ':')); print(f'wrote {len(A)} days to {out}')

if __name__ == '__main__': main()
