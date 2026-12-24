# Usage: python3 -I tools/kalibrering/ers_tral.py ers-2024.zip ers-2025.zip ers-2026.zip [--hal hauls.json]
# (the ERS zips from register.fiskeridir.no/vms-ers/ERS/, elektronisk-rapportering-ers-YYYY.zip; keep them outside the repo)
# The bottom trawl (gear 51 and 52) north of 62° N in Fiskeridirektoratet's ERS catch reports (DCA), Norwegian vessels of 28 m and over
# (steg 32a, H4a of docs/planer/havsteget-h4-tral.md; the pattern of ers_snurrevad.py). A haul is every species of one message with the
# same start time and start position, added up, from the newest version of the message only. A day is one vessel's hauls that began on one
# date. Shrimp hauls (over half the kilos) are left out: another permit and another trawl.
# Prints the minutes and the distance of a tow, the speed, the hauls and the kilos a day by month and by main area, the species, the depth.
# --hal writes one line per haul for tools/kalibrering/tral_fangst.mjs: the start in UTC, start and stop position, length, gross tonnage,
# minutes, depth at the start and the end, the mesh, kg by species, the main area, and a running number that the hauls of one vessel on one day share.
# No name, registration mark, call sign or vessel id is printed or written.
import collections, concurrent.futures, csv, io, json, math, sys, zipfile
from datetime import datetime

def num(s):
    try: return float(s.replace(',', '.'))
    except Exception: return None

def read(fn):
    zf = zipfile.ZipFile(fn); name = [n for n in zf.namelist() if 'dca' in n.lower()][0]
    r = csv.reader(io.TextIOWrapper(zf.open(name), encoding='utf-8-sig', newline=''), delimiter=';'); h = next(r); ix = {k: i for i, k in enumerate(h)}
    G, N, NAT = ix['Redskap FDIR (kode)'], ix['Meldingsnummer'], ix['Fartøynasjonalitet (kode)']
    best, hauls = {}, {}
    for row in r:
        if row[G] not in ('51', '52') or row[NAT] != 'NOR': continue
        g = lambda k: row[ix[k]]
        msg = (g('Registreringsmerke (ERS)') or g('Radiokallesignal (ERS)'), g('Meldingsår'), row[N]); ver = int(num(g('Meldingsversjon')) or 1)
        if ver < best.get(msg, 0): continue
        best[msg] = ver
        k = (msg, ver, g('Starttidspunkt'), g('Startposisjon bredde'), g('Startposisjon lengde'))
        c = hauls.get(k)
        if c is None:
            try: t = datetime.strptime(g('Starttidspunkt'), '%d.%m.%Y %H:%M:%S')
            except ValueError: continue
            c = hauls[k] = {'v': msg[0], 't': t, 'a': (num(g('Startposisjon bredde')), num(g('Startposisjon lengde'))), 'b': (num(g('Stopposisjon bredde')), num(g('Stopposisjon lengde'))),
                            'len': num(g('Største lengde')), 'bt': num(g('Bruttotonnasje 1969')), 'min': num(g('Varighet')), 'dep': (num(g('Havdybde start')), num(g('Havdybde stopp'))), 'mesh': num(g('Redskap maskevidde')),
                            'area': g('Hovedområde start (kode)'), 'sone': g('Sone (kode)'), 'gear': row[G], 'spec': g('Redskapsspesifikasjon (kode)'), 'prob': g('Redskap problem (kode)'), 'sp': collections.Counter()}
        kg = num(g('Rundvekt'))
        if kg: c['sp'][g('Art FAO (kode)')] += kg
    return [c for k, c in hauls.items() if best[k[0]] == k[1]]

def q(xs, p): xs = sorted(xs); return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else float('nan')
def nm(a, b): return 60 * math.hypot(a[0] - b[0], (a[1] - b[1]) * math.cos(math.radians((a[0] + b[0]) / 2)))
def mix(S, n=7):
    sp = collections.Counter()
    for c in S: sp.update(c['sp'])
    t = sum(sp.values()) or 1; return ', '.join(f'{s} {100 * v / t:.0f} %' for s, v in sp.most_common(n))

def main():
    a = sys.argv[1:]; out = None
    if '--hal' in a: i = a.index('--hal'); out = a[i + 1]; del a[i:i + 2]
    if not a: sys.exit('usage: ers_tral.py ers-YYYY.zip … [--hal hauls.json]')
    with concurrent.futures.ProcessPoolExecutor(3) as ex: L = [c for part in ex.map(read, a) for c in part]
    n0 = len(L); L = [c for c in L if c['len'] and c['len'] >= 28 and c['a'][0] and c['a'][0] >= 62 and c['b'][0]]
    rek = [c for c in L if c['sp']['PRA'] > 0.5 * sum(c['sp'].values()) or (c['mesh'] or 130) < 100]
    ids = {id(c) for c in rek}; L = [c for c in L if id(c) not in ids]
    print(f'{n0} bottom trawl hauls by Norwegian vessels, {len(L)} by 28 m and over north of 62° N without the {len(rek)} for shrimp; {len({c["v"] for c in L})} vessels')
    print('   gear ' + str(collections.Counter(c['gear'] for c in L)) + ', zone ' + str(collections.Counter(c['sone'] for c in L).most_common(5)) + ', mesh ' + str(collections.Counter(c['mesh'] for c in L).most_common(5)))
    for lab, lo, hi in (('28-55 m', 28, 55), ('55-65 m', 55, 65), ('65 m and over', 65, 999)):
        S = [c for c in L if lo <= c['len'] < hi]
        if not S: continue
        kg = [sum(c['sp'].values()) for c in S]; M = [c['min'] for c in S if c['min']]; day = collections.Counter(); dkg = collections.Counter(); dmin = collections.Counter()
        for c, w in zip(S, kg): k = (c['v'], c['t'].date()); day[k] += 1; dkg[k] += w; dmin[k] += c['min'] or 0
        v = [nm(c['a'], c['b']) / (c['min'] / 60) for c in S if c['min'] and c['min'] >= 60]; d = [nm(c['a'], c['b']) for c in S]
        print(f"{lab}: {len(S)} hauls, {len({c['v'] for c in S})} vessels, gross tonnage p25/50/75 {'/'.join(f'{q([c["bt"] or 0 for c in S], p):.0f}' for p in (.25, .5, .75))}")
        print(f"   minutes p10/25/50/75/90 {'/'.join(f'{q(M, p):.0f}' for p in (.1, .25, .5, .75, .9))}; nm from start to stop p25/50/75 {'/'.join(f'{q(d, p):.1f}' for p in (.25, .5, .75))}; knots made good p50/75/90 {'/'.join(f'{q(v, p):.1f}' for p in (.5, .75, .9))}")
        print(f"   kg a haul p10/25/50/75/90 {'/'.join(f'{q(kg, p):.0f}' for p in (.1, .25, .5, .75, .9))}, mean {sum(kg) / len(kg):.0f}, without fish {100 * sum(w <= 0 for w in kg) / len(kg):.1f} %; kg an hour of towing {60 * sum(kg) / sum(M):.0f}; hauls a day p25/50/75 {'/'.join(str(q(list(day.values()), p)) for p in (.25, .5, .75))}; hours of towing a day {sum(dmin.values()) / len(dmin) / 60:.1f}; kg a day p50/90 {q(list(dkg.values()), .5):.0f}/{q(list(dkg.values()), .9):.0f}, mean {sum(kg) / len(day):.0f}")
        print(f"   depth p10/50/90 {'/'.join(f'{q([abs(c["dep"][0] or 0) for c in S], p):.0f}' for p in (.1, .5, .9))}; gear trouble {100 * sum(c['prob'] not in ('', '0') for c in S) / len(S):.1f} %; {mix(S)}")
        for m in range(1, 13):
            T = [c for c in S if c['t'].month == m]; dd = {(c['v'], c['t'].date()) for c in T}; w = sum(sum(c['sp'].values()) for c in T); h = sum(c['min'] or 0 for c in T) / 60
            if T: dk = [dkg[k] for k in dd]; print(f'   month {m}: {len(T)} hauls, {len(dd)} days, mean {w / len(dd):.0f} kg a day (p50 {q(dk, .5):.0f}), {w / h:.0f} kg an hour; {mix(T, 6)}')
    S = L
    for ar, n in collections.Counter(c['area'] for c in S).most_common(14):
        for ms in ((2,), (4,), (6,), (11,)):
            T = [c for c in S if c['area'] == ar and c['t'].month in ms]
            if len(T) < 20: continue
            w = sum(sum(c['sp'].values()) for c in T); h = sum(c['min'] or 0 for c in T) / 60; dd = {(c['v'], c['t'].date()) for c in T}
            print(f'area {ar} month {ms[0]}: {len(T)} hauls, {w / len(dd):.0f} kg a day, {w / h:.0f} kg an hour, depth {q([abs(c["dep"][0] or 0) for c in T], .5):.0f} m; {mix(T, 6)}')
    if out:
        L.sort(key=lambda c: c['t']); nr = {}
        for c in L: nr.setdefault((c['v'], c['t'].date()), len(nr))
        json.dump([[c['t'].strftime('%Y-%m-%dT%H:%MZ'), *c['a'], *c['b'], c['len'], c['bt'], c['min'], *c['dep'], c['mesh'], dict(c['sp']), c['area'], nr[(c['v'], c['t'].date())]] for c in L], open(out, 'w'), separators=(',', ':'))
        print(f'wrote {len(L)} hauls to {out}')

if __name__ == '__main__': main()
