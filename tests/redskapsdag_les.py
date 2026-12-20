"""Reads what tests/redskapsdag.py played (B1 of docs/planer/balanse-redskap.md) and writes the tables: for every boat and gear the owner's
gross and net a game day, the net an hour at sea, the kilos, where the minutes went and how often the hold came in full, as the median
with the spread (the quartiles) and the number of weeks behind it. A week is one run: a harbour, a month, a seed.
  gross   the first-hand value with the supplements (the accounts «fisk» and «tillegg»)
  net     what is left for the owner: the gross less the levies, the crew's shares, diesel, ice, bait (bought by the plan and used from
          the store aboard), gear, harbour dues and the rest of the costs booked that week
  python3 tests/redskapsdag_les.py <logs or json files ...> [--md]
"""
import glob, json, statistics as st, sys
OUTK = ['trekk', 'mannskap', 'kvote', 'diesel', 'is', 'agn', 'redskap', 'verft', 'havn', 'proviant', 'forsikring', 'renter', 'regnskap', 'land']
BOATS = ['skiff', 'trebat', 'snekke', 'plastsjark', 'sjark', 'hurtigsjark', 'sjarkny', 'breisjark', 'kyst15', 'kyst21']
RIGS = ['juksa', 'line', 'garn', 'teiner']


def load(paths):
    R = []
    for p in paths:
        for f in sorted(glob.glob(p)):
            if f.endswith('.json'):
                R += json.load(open(f))
            else:
                R += [json.loads(ln) for ln in open(f) if ln.startswith('{')]
    return R


def row(r):
    c, a, days = r['c'], r.get('acct') or {}, r['c'].get('days', 7)
    gross = a.get('fisk', 0) + a.get('tillegg', 0)
    cost = -sum(a.get(k, 0) for k in OUTK) + (r.get('bait') or {}).get('kr', 0)
    m = r.get('min') or {}
    tot = sum(m.values()) or 1
    sea = m.get('sea', 0) + sum(v for k, v in m.items() if k.startswith('g:st:'))
    land = r.get('land') or []
    g = r.get('gear')
    out = sum(1 for d in r.get('days') or [] if d.get('out'))
    return {'boat': c['boat'], 'rig': c['rig'], 'port': c['port'], 'month': c['month'], 'seed': c['seed'], 'tag': c.get('tag'), 'kode': c.get('kode', ''), 'place': c.get('place', 'best'),
            'stock': c.get('stock', 'own'), 'line': c.get('line', 'ny'), 'crewless': 'crew' in c, 'rhythm': (r.get('made') or {}).get('rhythm'),
            'gross': gross / days, 'net': (gross - cost) / days, 'lott': -a.get('mannskap', 0) / days, 'fuel': -a.get('diesel', 0) / days,
            'bait': (-a.get('agn', 0) + (r.get('bait') or {}).get('kr', 0)) / days, 'kg': (r.get('sum') or {}).get('kg', 0) / days,
            'kr_out': (r.get('sum') or {}).get('kr', 0) / out if out else 0, 'kg_out': (r.get('sum') or {}).get('kg', 0) / out if out else 0, 'sea_out': sea / 60 / out if out else 0, 'kr_sea': (r.get('sum') or {}).get('kr', 0) / (sea / 60) if sea > 30 else 0, 'jigAdd': bool(c.get('jigAdd')), 'out': out / max(1, len(r.get('days') or [1])),
            'seaH': sea / 60 / days, 'netH': (gross - cost) / (sea / 60) if sea > 30 else 0,
            'p_sea': sea / tot, 'p_wx': (m.get('w:wx', 0) + m.get('g:shelter', 0)) / tot, 'p_rest': (m.get('w:rest', 0) + m.get('w:dep', 0) + m.get('w:energy', 0)) / tot,
            'p_act': m.get('act', 0) / tot, 'p_jobs': m.get('w:jobs', 0) / tot, 'p_idle': m.get('w:idle', 0) / tot,
            'unitKg': (g['kg'] / g['units'] if g and g.get('units') else 0), 'unitsDay': (g['units'] / days if g else 0), 'cap': sum(q[1] for q in (r.get('made') or {}).get('places', [])),
            'full': sum(1 for k in land if k >= 0.9 * (r.get('hold') or 1e9)) / len(land) if land else 0, 'trips': len(land) / days, 'err': r.get('err')}


def q(v, p):
    v = sorted(v)
    if not v:
        return 0
    i = (len(v) - 1) * p
    lo = int(i)
    return v[lo] + (v[min(lo + 1, len(v) - 1)] - v[lo]) * (i - lo)


def kr(v):
    return f'{round(v / 100) * 100:,.0f}'.replace(',', ' ')


def table(rows, keys, cols, title):
    G = {}
    for r in rows:
        G.setdefault(tuple(r[k] for k in keys), []).append(r)
    print('\n### ' + title + '\n')
    print('| ' + ' | '.join(keys + [c[0] for c in cols] + ['N']) + ' |')
    print('|' + '---|' * (len(keys) + len(cols) + 1))
    order = lambda k: tuple(BOATS.index(x) if x in BOATS else RIGS.index(x) if x in RIGS else x for x in k)
    for k in sorted(G, key=order):
        g = G[k]
        print('| ' + ' | '.join([str(x) for x in k] + [c[1](g) for c in cols] + [str(len(g))]) + ' |')
    return G


med = lambda f: (lambda g: kr(st.median(r[f] for r in g)))
spread = lambda f: (lambda g: kr(q([r[f] for r in g], .25)) + '–' + kr(q([r[f] for r in g], .75)))
pct = lambda f: (lambda g: f'{100 * st.mean(r[f] for r in g):.0f} %')
num = lambda f, d=1: (lambda g: f'{st.median(r[f] for r in g):.{d}f}')


def main():
    R = [row(r) for r in load([a for a in sys.argv[1:] if not a.startswith('--')]) if not r.get('err')]
    # (the first old-line weeks had the plan's hauling pace in the wrong unit, 20 hours a tub: left out, and played again as C2 and V2)
    R = [r for r in R if not ((r['tag'] == 'C' and r['line'] in ('gammel', 'fangst')) or (r['tag'] == 'V' and r['rig'] == 'line'))]
    for r in R:
        r['tag'] = {'C2': 'C', 'V2': 'V'}.get(r['tag'], r['tag'])
    E = [r for r in load([a for a in sys.argv[1:] if not a.startswith('--')]) if r.get('err')]
    print(f'{len(R)} weeks read, {len(E)} with an error')
    for e in E[:8]:
        print('  ERR', e['c'], str(e['err'])[:160])
    A = [r for r in R if r['tag'] == 'A']
    base = {}
    for b in BOATS:
        v = [r['net'] for r in A if r['boat'] == b and r['rig'] == 'juksa']
        base[b] = st.median(v) if v else 0
    rel = lambda g: (f"{100 * st.median(r['net'] for r in g) / base[g[0]['boat']]:.0f} %" if base.get(g[0]['boat']) else '–')
    C1 = [('brutto/dag', med('gross')), ('netto/dag', med('net')), ('netto kvartiler', spread('net')), ('av juksa', rel), ('netto/time på sjøen', med('netH')), ('kg/dag', med('kg')),
          ('lott/dag', med('lott')), ('diesel/dag', med('fuel')), ('agn/dag', med('bait')), ('turer/dag', num('trips', 2)), ('fullt rom', pct('full')), ('kr/dag ute etter lott', med('kr_out')), ('timer på sjøen/dag', num('seaH', 1))]
    table(A, ['boat', 'rig'], C1, 'A. Erfaren (beste plass innen en times seiling), egen nedfisking, fullt mannskap: alle havner og begge måneder')
    table(A, ['boat', 'rig'], [('på sjøen', pct('p_sea')), ('vær og ly', pct('p_wx')), ('hvile og avgang', pct('p_rest')), ('egning/arbeid', pct('p_jobs')), ('ut og inn av havna', pct('p_act')), ('ledig', pct('p_idle')), ('dager ute', pct('out')), ('døgndrift', lambda g: f"{100 * sum(1 for r in g if r['rhythm'] == 'watch') / len(g):.0f} %")], 'A. Hvor minuttene gikk')
    table([r for r in A if r['rig'] != 'juksa'], ['boat', 'rig'], [('enheter om bord', num('cap', 0)), ('trukket per dag', num('unitsDay', 1)), ('andel av det båten har', lambda g: f"{100 * st.median(r['unitsDay'] / r['cap'] for r in g if r['cap']):.0f} %" if any(r['cap'] for r in g) else '–'), ('kg per enhet trukket', num('unitKg', 0)), ('kvartiler', lambda g: f"{q([r['unitKg'] for r in g], .25):.0f}–{q([r['unitKg'] for r in g], .75):.0f}")], 'A. Redskapet: hvor mye som trekkes, og hva hver enhet gir (spillets «vanlig»: 40 kg per garn, 100 per stamp, 20 per teine)')
    table(A, ['port', 'month', 'rig'], [('netto/dag median over båtene', med('net')), ('kg/dag', med('kg')), ('dager ute', pct('out'))], 'A. Havn og måned')
    for port in sorted({r['port'] for r in A}):
        for mth in sorted({r['month'] for r in A}):
            sub = [r for r in A if r['port'] == port and r['month'] == mth]
            b2 = {b: st.median([r['net'] for r in sub if r['boat'] == b and r['rig'] == 'juksa'] or [0]) for b in BOATS}
            table(sub, ['boat', 'rig'], [('netto/dag', med('net')), ('av juksa her', lambda g: f"{100 * st.median(r['net'] for r in g) / b2[g[0]['boat']]:.0f} %" if b2[g[0]['boat']] > 0 else '–'), ('kg/dag', med('kg'))], f'A. {port}, måned {mth}')
    B = [r for r in R if r['tag'] == 'B']
    if B:
        A1 = {(r['boat'], r['rig'], r['port'], r['month']): r for r in A if r['seed'] == 1}
        for r in B:
            a = A1.get((r['boat'], r['rig'], r['port'], r['month']))
            r['vs'] = a['net'] / r['net'] if a and r['net'] > 0 else None
        table(B, ['boat', 'rig'], [('netto/dag nybegynner', med('net')), ('kvartiler', spread('net')), ('erfaren mot nybegynner', lambda g: (lambda v: f'{100 * st.median(v):.0f} %' if v else '–')([r['vs'] for r in g if r['vs']])), ('kg/dag', med('kg'))], 'B. Nybegynner (nærmeste lovlige plass 5–10 km fra havna)')
    C = [r for r in R if r['tag'] == 'C'] + [r for r in A if r['rig'] == 'line' and r['month'] == 3 and r['seed'] in (1, 2)]
    if C:
        table(C, ['boat', 'line'], [('netto/dag', med('net')), ('kvartiler', spread('net')), ('av juksa', rel), ('kg/dag', med('kg')), ('netto/time på sjøen', med('netH'))], 'C. Lina: som før 19.12, bare fangsten doblet, bare tiden halvert, og begge (ny); mars')
    D = [r for r in R if r['tag'] == 'D'] + [r for r in A if r['port'] == 'Husøy' and r['month'] == 3 and r['seed'] in (1, 2) and r['boat'] in ('snekke', 'sjark', 'sjarkny')]
    if D:
        table(D, ['port', 'place', 'stock', 'rig'], [('netto/dag median over tre båter', med('net')), ('kg/dag', med('kg'))], 'D. Bestanden: uten uttak, eget uttak, og med de andre spillernes uttak (mars)')
        table(D, ['port', 'boat', 'rig', 'place', 'stock'], [('netto/dag', med('net')), ('kg/dag', med('kg'))], 'D. Bestanden, per båt')
    Ex = [r for r in R if r['tag'] == 'E']
    if Ex:
        Am = [r for r in A if r['month'] == 3 and r['seed'] == 1 and r['port'] in ('Husøy', 'Rørvik') and r['boat'] in {x['boat'] for x in Ex}]
        for r in Am:
            r['crewless'] = False
        table(Ex + Am, ['boat', 'rig', 'crewless'], [('rytme', lambda g: '/'.join(sorted({str(r['rhythm']) for r in g}))), ('netto/dag', med('net')), ('kg/dag', med('kg')), ('lott/dag', med('lott')), ('ut og inn av havna', pct('p_act'))], 'E. Fullt mannskap mot én mann færre (mars, Husøy og Rørvik)')
    V = [r for r in R if r['tag'] == 'V']
    if V:
        cols = [('kr per dag ute, etter lott', med('kr_out')), ('kg per dag ute', med('kg_out')), ('kr per time på sjøen', med('kr_sea')), ('timer på sjøen per dag ute', num('sea_out', 1))]
        table(V, ['boat', 'rig'], cols + [('laveste–høyeste kr per dag ute', lambda g: kr(min(r['kr_out'] for r in g)) + '–' + kr(max(r['kr_out'] for r in g)))], 'V. Spillernes sesong (juli) og lina de har (gammel): slik plan_day fører dagen, alle seks oppsett')
        table(V, ['port', 'place', 'stock', 'rig'], cols, 'V. Det samme per oppsett, median over båtene')
    VG = [r for r in R if r['tag'] == 'VG']
    if VG:
        table(VG, ['boat', 'rig'], cols + [('laveste–høyeste kr per dag ute', lambda g: kr(min(r['kr_out'] for r in g)) + '–' + kr(max(r['kr_out'] for r in g)))], 'VG. Det samme med juksa ved siden av redskapet (fire oppsett)')
    G = [r for r in R if r['tag'] == 'G']
    if G:
        A1 = [r for r in A if r['seed'] == 1]
        for r in A1:
            r['jigAdd'] = False
        table(G + A1, ['boat', 'rig', 'jigAdd'], [('netto/dag', med('net')), ('kvartiler', spread('net')), ('av juksa', rel), ('kg/dag', med('kg')), ('netto/time på sjøen', med('netH')), ('timer på sjøen/dag', num('seaH', 1)), ('ledig', pct('p_idle'))], 'G. Redskapet alene og med juksa ved siden av (frø 1, tre havner, mars og august)')
    # K: the control after the fix of the round-the-clock plan (20.12.2026): the plan buys the bait itself (agn:'plan'), the old and the
    # new line and the jig alone, five seeds; `kode` says which build the week was played on ('før' the fix, 'etter' it)
    Kc = [r for r in R if r['tag'] == 'K']
    if Kc:
        for r in Kc:
            r['line'] = r['line'] if r['rig'] == 'line' else ''
        kb = {}
        for r in Kc:
            if r['rig'] == 'juksa':
                kb.setdefault((r['boat'], r['kode']), []).append(r['net'])
        relk = lambda g: (lambda b: f"{100 * st.median(r['net'] for r in g) / st.median(b):.0f} %" if b else '–')(kb.get((g[0]['boat'], g[0]['kode'])) or kb.get((g[0]['boat'], 'etter')))
        table(Kc, ['boat', 'rig', 'line', 'kode'], [('netto/dag', med('net')), ('kvartiler', spread('net')), ('laveste–høyeste', lambda g: kr(min(r['net'] for r in g)) + '–' + kr(max(r['net'] for r in g))), ('av juksa', relk), ('kg/dag', med('kg')),
              ('enheter trukket/dag', num('unitsDay', 1)), ('agn/dag', med('bait')), ('på sjøen', pct('p_sea')), ('egning/arbeid', pct('p_jobs')), ('ut og inn av havna', pct('p_act')), ('ledig', pct('p_idle')), ('døgndrift', lambda g: f"{100 * sum(1 for r in g if r['rhythm'] == 'watch') / len(g):.0f} %")],
              'K. Kontrollen etter rettingen av døgndriften: planen kjøper agnet selv, fem frø')
    if '--rows' in sys.argv:
        json.dump(R, open(sys.argv[sys.argv.index('--rows') + 1], 'w'), ensure_ascii=False)


if __name__ == '__main__':
    main()
