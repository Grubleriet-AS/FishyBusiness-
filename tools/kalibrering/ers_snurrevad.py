# Usage: python3 -I tools/kalibrering/ers_snurrevad.py ers-2025.zip ers-2026.zip [--mnd] [--kast casts.json]
# (the ERS zips from register.fiskeridir.no/vms-ers/ERS/, elektronisk-rapportering-ers-YYYY.zip; keep them outside the repo)
# The Danish seine (gear 61) from Fiskeridirektoratet's ERS catch reports (DCA), Norwegian vessels under 28 m (steg 278, SN1 of
# docs/planer/snurrevad.md; the pattern of ers_garn.py). A cast is every species of one message with the same start time and start
# position, added up, from the newest version of the message only. Vessels under 15 m do not send these messages.
# --kast writes one line per cast for tools/kalibrering/snurrevad_lov.mjs, which asks the game's rules about each: the start in UTC,
# start and stop position, the vessel's length and width, minutes, depth, kg by species and a running number that the casts of one vessel
# on one day share (steg 279: the kilos of a day), given in the order of time over all the vessels. No name, registration mark, call sign
# or vessel id is printed or written. --mnd prints the kilos a cast and a day month by month (the targets of tools/kalibrering/snurrevad_fangst.mjs).
import collections, concurrent.futures, csv, io, json, sys, zipfile
from datetime import datetime

def num(s):
    try: return float(s.replace(',', '.'))
    except Exception: return None

def read(fn):
    zf = zipfile.ZipFile(fn); name = [n for n in zf.namelist() if 'dca' in n.lower()][0]
    r = csv.reader(io.TextIOWrapper(zf.open(name), encoding='utf-8-sig', newline=''), delimiter=';'); h = next(r); ix = {k: i for i, k in enumerate(h)}
    G, N, NAT = ix['Redskap FDIR (kode)'], ix['Meldingsnummer'], ix['Fartøynasjonalitet (kode)']
    best, casts = {}, {}
    for row in r:
        if row[G] != '61' or row[NAT] != 'NOR': continue
        g = lambda k: row[ix[k]]
        # (a message's number starts afresh each year, so the year is part of what tells two messages apart)
        msg = (g('Registreringsmerke (ERS)') or g('Radiokallesignal (ERS)'), g('Meldingsår'), row[N]); ver = int(num(g('Meldingsversjon')) or 1)
        if ver < best.get(msg, 0): continue
        best[msg] = ver
        k = (msg, ver, g('Starttidspunkt'), g('Startposisjon bredde'), g('Startposisjon lengde'))
        c = casts.get(k)
        if c is None:
            try: t = datetime.strptime(g('Starttidspunkt'), '%d.%m.%Y %H:%M:%S')
            except ValueError: continue
            c = casts[k] = {'v': msg[0], 't': t, 'a': (num(g('Startposisjon bredde')), num(g('Startposisjon lengde'))), 'b': (num(g('Stopposisjon bredde')), num(g('Stopposisjon lengde'))),
                            'len': num(g('Største lengde')), 'beam': num(g('Bredde')), 'min': num(g('Varighet')), 'dep': num(g('Havdybde start')), 'area': g('Hovedområde start (kode)'),
                            'prob': g('Redskap problem (kode)'), 'sp': collections.Counter()}
        kg = num(g('Rundvekt'))
        if kg: c['sp'][g('Art FAO (kode)')] += kg
    return [c for k, c in casts.items() if best[k[0]] == k[1]]

def q(xs, p): xs = sorted(xs); return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else float('nan')

def main():
    a = sys.argv[1:]; out = None; mnd = '--mnd' in a
    if mnd: a.remove('--mnd')
    if '--kast' in a: i = a.index('--kast'); out = a[i + 1]; del a[i:i + 2]
    if not a: sys.exit('usage: ers_snurrevad.py ers-YYYY.zip … [--mnd] [--kast casts.json]')
    with concurrent.futures.ProcessPoolExecutor() as ex: L = [c for part in ex.map(read, a) for c in part]
    n0 = len(L); L = [c for c in L if c['len'] and c['len'] < 28]
    print(f'casts: {n0} by Norwegian vessels, {len(L)} under 28 m')
    for lab, lo, hi in (('15-21 m', 15, 21), ('21-28 m', 21, 28), ('under 15 m', 0, 15)):
        S = [c for c in L if lo <= c['len'] < hi]
        if not S: print(f'{lab}: none'); continue
        kg = [sum(c['sp'].values()) for c in S]; mins = [c['min'] for c in S if c['min']]; day = collections.Counter(); dkg = collections.Counter()
        for c, w in zip(S, kg): day[(c['v'], c['t'].date())] += 1; dkg[(c['v'], c['t'].date())] += w
        sp = collections.Counter()
        for c in S: sp.update(c['sp'])
        tot = sum(sp.values())
        print(f"{lab}: {len(S)} casts, {len({c['v'] for c in S})} vessels; kg a cast p25/50/75/90 {'/'.join(f'{q(kg, p):.0f}' for p in (.25, .5, .75, .9))}; minutes p25/50/75 {'/'.join(f'{q(mins, p):.0f}' for p in (.25, .5, .75))}; "
              f"casts a day p50/90 {q(list(day.values()), .5)}/{q(list(day.values()), .9)}; kg a day p50 {q(list(dkg.values()), .5):.0f}; gear trouble {100 * sum(c['prob'] not in ('', '0') for c in S) / len(S):.1f} %")
        print('   species: ' + ', '.join(f'{s} {100 * v / tot:.0f} %' for s, v in sp.most_common(6)) + '; by month: ' + ', '.join(f'{m}:{sum(c["t"].month == m for c in S)}' for m in range(1, 13)))
        for m in range(1, 13) if mnd else ():
            k = [w for c, w in zip(S, kg) if c['t'].month == m]; d = [w for (_, t), w in dkg.items() if t.month == m]
            print(f'   month {m}: {len(k)} casts, kg a cast p50/90 {q(k, .5):.0f}/{q(k, .9):.0f}, without fish {100 * sum(w <= 0 for w in k) / max(1, len(k)):.1f} %; {len(d)} days, kg a day p50/90 {q(d, .5):.0f}/{q(d, .9):.0f}')
    if out:
        L.sort(key=lambda c: c['t'])
        nr = {}
        for c in L: nr.setdefault((c['v'], c['t'].date()), len(nr))
        json.dump([[c['t'].strftime('%Y-%m-%dT%H:%MZ'), *c['a'], *c['b'], c['len'], c['beam'], c['min'], c['dep'], dict(c['sp']), nr[(c['v'], c['t'].date())]] for c in L], open(out, 'w'), separators=(',', ':'))
        print(f'wrote {len(L)} casts to {out}')

if __name__ == '__main__': main()
