"""Two builds side by side, week for week (B1 of docs/planer/balanse-redskap.md, 21.12.2026): what tests/redskapsdag.py played with the same
runs against a build before a change and one after it (KYST_DIST), read as pairs: the same boat, harbour, month and seed in both. For each
boat and harbour the median and the mean of the owner's net a game day and what goes into it, the difference pair by pair, and from the
log (the runs must have «trace»: 3000) the turns back to shelter, the hours the nets stood at each haul and the strings lost.
  python3 tests/redskapsdag_par.py <before.json> <after.json> [-v]
"""
import json, re, statistics as st, sys
from redskapsdag_les import row


def load(f):
    return {(r['c']['boat'], r['c']['port'], r['c'].get('month', 3), r['c']['seed']): r for r in json.load(open(f)) if not r.get('err')}


def facts(r):
    w, m, log, g = row(r), r.get('min') or {}, r.get('log') or [], r.get('gear') or {}
    soak = [int(x.group(1)) for t, s in log for x in [re.search(r'Trekker garn: \d+ garn, sto (\d+) t', s)] if x]
    return {'net': w['net'], 'gross': w['gross'], 'kg': r['sum']['kg'] / r['c'].get('days', 7), 'units': g.get('units', 0), 'sets': g.get('n', 0), 'lost': g.get('lost', 0),
            'sea': (m.get('sea', 0) + sum(v for k, v in m.items() if k.startswith('g:st:'))) / 60, 'wx': m.get('w:wx', 0) / 60, 'quay': m.get('w:idle', 0) / 60,
            'krkg': (r['acct'].get('fisk', 0) / r['sum']['kg']) if r['sum']['kg'] else 0, 'fuel': w['fuel'], 'ly': sum(1 for e in r.get('ev') or [] if e[1].startswith('ly:')), 'late': sum(1 for h in soak if h >= 27), 'soak': soak}


if __name__ == '__main__':
    A, B = load(sys.argv[1]), load(sys.argv[2])
    keys = sorted(set(A) & set(B))
    for boat, port, month in sorted({k[:3] for k in keys}):
        K = [k for k in keys if k[:3] == (boat, port, month)]
        fa, fb = [facts(A[k]) for k in K], [facts(B[k]) for k in K]
        print('\n== %s %s, month %d: %d weeks in pairs' % (boat, port, month, len(K)))
        for f in ('net', 'gross', 'kg', 'krkg', 'units', 'sets', 'lost', 'sea', 'quay', 'wx', 'fuel', 'ly', 'late'):
            print('  %-6s before median %8.1f mean %8.1f | after median %8.1f mean %8.1f' % (f, st.median(x[f] for x in fa), st.mean(x[f] for x in fa), st.median(x[f] for x in fb), st.mean(x[f] for x in fb)))
        d = [y['net'] - x['net'] for x, y in zip(fa, fb)]
        print('  net, pair by pair: median %+.0f, mean %+.0f, up in %d of %d' % (st.median(d), st.mean(d), sum(1 for v in d if v > 0), len(d)))
        if '-v' in sys.argv:
            for k, x, y in zip(K, fa, fb):
                print('   seed %2d  before net %6.0f units %3d ly %d | after net %6.0f units %3d ly %d soak %s lost %d' % (k[3], x['net'], x['units'], x['ly'], y['net'], y['units'], y['ly'], y['soak'], y['lost']))
