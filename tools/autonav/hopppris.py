#!/usr/bin/env python3
"""Hopp-prisen med de to Autonavene: what «Hopp» costs on the same trips with the old and the new Autonav (Autonav 2.0 F6, steg 146,
«Ferdig når» 7a in docs/planer/start/146.md).

From each start harbour to the nearest harbour past 5, 14, 18, 24, 30, 38, 55 and 90 km, each with one boat and one wind (the lengths the
players hop: median 19 real minutes). The way is laid by the old one and by the new one at the same clock and in the same weather, each on the depths and berths its players have, and the hop
is worked out from the cast-off (core/06j-hopp.js hopRun(false): nothing is bought and nothing in the trip is changed). Writes one line of JSON per trip, and the sums.

    KYST_DIST=<a vec build> python3 tools/autonav/hopppris.py --ut FILE.jsonl [--havner Bergen,Tromsø] [--les FILE,FILE]   (--les: only the sums of files written before)
"""
import argparse, asyncio, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tests')]
HAVNER = ['Kristiansand', 'Egersund', 'Bergen', 'Florø', 'Ålesund', 'Kristiansund', 'Rørvik', 'Bodø', 'Svolvær', 'Andenes', 'Tromsø', 'Hammerfest', 'Honningsvåg', 'Vardø', 'Oslo', 'Stavanger', 'Måløy', 'Brønnøysund', 'Harstad', 'Båtsfjord']
TURER = [(5, 'sjark', 3), (14, 'kyst15', 9), (18, 'trebat', 0), (24, 'kyst21', 9), (30, 'sjark', 9), (38, 'kyst21', 14), (55, 'kyst15', 3), (90, 'kyst21', 0)]
PAR = """([name, kms]) => { const F = PORTS.find(p => p.name === name) || PORTS.find(p => p.name.startsWith(name)); if (!F) return null;
  const C = PORTS.filter(p => p.id !== F.id && !p.naust).map(p => [dist(p.p, F.p), p]).sort((x, y) => x[0] - y[0]); return {id:F.id, name:F.name, til:kms.map(k => { const c = C.find(x => x[0] > k); return c && {id:c[1].id, name:c[1].name}; })}; }"""
HOPP = """() => { BK.from = BK.put(BK.A); BK.plan(BK.R.r, BK.Z, BK.R.nt, true); const b = S.boat, st = b.status; b.status = 'sailing'; try { const q = hopRun(false); return q.why ? {why:q.why[0]} : {min:q.min, real:+(q.realMin || q.real).toFixed(2), kr:q.kr}; } finally { b.status = st; } }"""


def sums(R):
    ok = [r for r in R if r.get('ny', {}).get('kr') and r.get('gml', {}).get('kr')]; print('turer med begge: %d av %d' % (len(ok), len(R)))
    if not ok: return
    for lab, f in (('alle', lambda r: True), ('over 7 ekte min', lambda r: r['gml']['real'] >= 7), ('12 til 30 ekte min', lambda r: 12 <= r['gml']['real'] <= 30)):
        q = [r for r in ok if f(r)]
        if not q: continue
        k0, k1, m0, m1 = (sum(r[a][b] for r in q) for a, b in (('gml', 'kr'), ('ny', 'kr'), ('gml', 'real'), ('ny', 'real')))
        d = sorted(r['ny']['kr'] - r['gml']['kr'] for r in q)
        print('%-20s %3d turer: %d kr mot %d kr (%+.1f %%), %.0f mot %.0f ekte min (%+.1f %%); dyrere %d, billigere %d, likt %d; median %+d kr, fra %+d til %+d' % (
            lab, len(q), k1, k0, 100 * (k1 / k0 - 1), m1, m0, 100 * (m1 / m0 - 1), sum(x > 0 for x in d), sum(x < 0 for x in d), sum(x == 0 for x in d), d[len(d) // 2], d[0], d[-1]))


async def main(a):
    from playwright.async_api import async_playwright
    import benk
    from _env import boot, GAME
    ns = {'__file__': os.path.join(ROOT, 'tests', 'allesteder.py'), '__name__': 'x'}; exec(compile(open(ns['__file__']).read().split('async def main')[0], 'allesteder', 'exec'), ns)
    R = []; errs = []; base = GAME + ('' if 'no3d' in GAME else ',no3d')
    async with async_playwright() as p:
        br = await p.chromium.launch(); pgs = {}

        async def start(m):   # (each in the page its players have: the old one on the depths and berths of today, the new one on the chart's own)
            pg = pgs[m] = await (await br.new_context(viewport={'width': 1280, 'height': 800})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            await boot(pg, base + (',autonav2,dybde2' if m == 'ny' else '')); await pg.evaluate(ns['SETUP'], ['kyst21', 0, True])
            for f in ('benkobs.js', 'benk.js'): await pg.evaluate(open(os.path.join(HERE, f)).read())
            await pg.evaluate("ny => { BK.tank = true; BK.ny = ny; }", m == 'ny')

        async def one(m, fra, til, typ, vind):
            pg = pgs[m]
            try:
                pr = await pg.evaluate(benk.PREP, [{'port': fra}, {'port': til}, typ, 6, 300, 0])
                if pr.get('skip'): return {'why': 'stedet tar ikke båten'}
                await pg.evaluate("w => { WX_FORCE = {w, d:225}; }", vind); q = await pg.evaluate(benk.ROUTE, True)
                return {'why': q['why']} if q.get('why') else {**(await pg.evaluate(HOPP)), 'nm': q.get('nm')}
            except Exception as e: return {'why': 'feil: ' + str(e)[:160]}
        await asyncio.gather(start('gml'), start('ny'))
        with open(a.ut, 'w') as out:
            for navn in a.havner.split(','):
                P = await pgs['ny'].evaluate(PAR, [navn, [t[0] for t in TURER]])
                if not P: print('fant ikke', navn); continue
                for z, (km, typ, vind) in zip(P['til'], TURER):
                    g, n = await asyncio.gather(*(one(m, P['id'], z['id'], typ, vind) for m in ('gml', 'ny')))
                    r = {'fra': P['name'], 'til': z['name'], 'bat': typ, 'vind': vind, 'gml': g, 'ny': n}; R.append(r); out.write(json.dumps(r, ensure_ascii=False) + '\n'); out.flush()
                print(P['name'], len(R), flush=True)
        print('sidefeil', errs[:3]); await br.close()
    sums(R)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--ut'); ap.add_argument('--havner', default=','.join(HAVNER)); ap.add_argument('--les'); a = ap.parse_args()
    if a.les: sums([json.loads(l) for f in a.les.split(',') for l in open(f)])
    else: asyncio.run(main(a))
