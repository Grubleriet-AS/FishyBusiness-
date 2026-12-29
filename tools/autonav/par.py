#!/usr/bin/env python3
"""The new Autonav (17c-plan.js planBane) between every pair of places tests/allpairs.py asks (each plant, yard and shop to its four
nearest and the nearest of each kind, both ways) and on the four long ways, for the skiff, the sjark, the 21 m vessel and the biggest
boat both places take (Autonav 2.0 F4, steg 144: «0 uten vei, bortsett fra steder med en grense»). Only the way is found, nothing is
sailed (that is benk.py's). A place a boat has a limit at (placeWhy: the quay, src/data/innseiling.json) is counted apart.

Needs the whole coast and the vec packs in dist-vec/, as benk.py. One line per pair and boat goes to FILE; those it has are not taken again.
    python3 tools/autonav/par.py FILE.jsonl [--del i/n] [--bat skiff,sjark,kyst21,størst] [--lange] [--bare a>b,c>d] [--hver n]
                                 [--uten-dybde] [--strupet] [--vist] [--secs 240]
    python3 tools/autonav/par.py --rapport FILE.jsonl [FILE ...]
    python3 tools/autonav/par.py --til-nettet FILE.jsonl [FILE ...] > tools/leia/kaipar.json   (the pairs the net lacks a way for)
--lange: the long ways alone (BYER). --strupet: the CPU slowed four times, as benk.py --bare-cpu (run alone, or the times are not the
machine's own). --vist: the same times, as the player has them (benk.js plott), at full speed. --uten-dybde: without the chart's own depths (#dybde2), which are on here: Autonav 2.0 opens with them.
"""
import argparse, asyncio, collections, json, os, statistics, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tests'))
BOATS = ['skiff', 'sjark', 'kyst21', 'størst']
# --lange, beside allpairs' own four (between fish plants): the towns' own quays, and the yards and plants there that take the ocean vessels
# (Oslo–Kirkenes, Kristiansand–Hammerfest, Bergen–Svolvær, Bodø–Alta; the nearest place to Kirkenes is Bugøynes, for the big ones Vadsø)
BYER = [('sv511200_1400891', 'mF69'), ('mVA94', 'sb1069407_186603'), ('sv217683_1316727', 'mN717'), ('mN905', 'sb1067558_264585'),
        ('sv511200_1400891', 'mTF57'), ('sv341098_1582097', 'sv1057144_175807'), ('sv217683_1316727', 'sv730915_481079'), ('sv723702_585543', 'mTF4')]

ONE = r"""async ([a, b, type, plott]) => { BK.strek = a + '>' + b; // (the room to turn is read off the map round the place, and «fits» where that is not in: asked for each as it comes in, before the other's map takes its place)
  const at = async id => { const E = await BK.end({port:id}); if (!E.skip) await mapNeed(E.p, 1); if (!E.skip) for (const t of Object.keys(VESSELS)) BK.takes(E, t); return E; }, A = await at(a), Z = await at(b); if (A.skip || Z.skip) return {skip:A.skip || Z.skip};
  if (type === 'størst'){ type = Object.keys(VESSELS).filter(t => !BK.takes(A, t) && !BK.takes(Z, t)).sort((p, q) => VESSELS[q].len - VESSELS[p].len)[0]; if (!type) return {skip:'ingen båt passer begge'}; if (['skiff', 'sjark', 'kyst21'].includes(type)) return {skip:'samme båt som en annen i lista', type}; }
  const wa = BK.takes(A, type), wz = BK.takes(Z, type); if (wa || wz) return {skip:'grense: ' + (wa || wz), type};
  BK.cond([type, 3, 225, 0]); BK.A = A; BK.Z = Z; BK.from = BK.put(A); BK.R = null; await BK.vecReady([BK.from]); await BK.vecReady([Z.p]);
  if (plott){ const P = await BK.plott(Z, null); return {type, air:+(dist(A.p, Z.p) / NM).toFixed(2), ...P, st:'vist'}; }   // (--strupet and --vist: as the player has it, the way shown (ms) and the last one found behind it (alt))
  const air = dist(A.p, Z.p) / NM, q = await BK.route(A, Z, BK.from), base = {type, air:+air.toFixed(2)};
  if (!q.r) return {...base, why:q.why, cause:q.cause, at:q.at ? (p => [+p.lat.toFixed(4), +p.lon.toFixed(4)])(natLL({x:q.at[0] / 1000, y:q.at[1] / 1000})) : null, ms:q.ms, gap:q.gap, tries:q.tries, tiles:q.tiles};
  return {...base, nm:+q.r.nm.toFixed(2), ms:q.ms, gap:q.gap, st:q.st, led:q.r.bane.led || null}; }"""


async def run(a):
    os.environ.setdefault('KYST_DIST', os.path.join(ROOT, 'dist-vec'))
    if not os.path.isdir(os.path.join(ROOT, 'tools', 'map', 'out', 'game')): sys.exit('the whole coast is not in the build (benk.py says how)')
    src = open(os.path.join(ROOT, 'tests', 'allesteder.py'), encoding='utf-8').read().split('\nasync def main():')[0]
    ns = {'__file__': os.path.join(ROOT, 'tests', 'allesteder.py'), '__name__': 'allesteder_js'}; exec(compile(src, ns['__file__'], 'exec'), ns)
    # allpairs' own list of pairs: its source up to CHECK
    ap = open(os.path.join(ROOT, 'tests', 'allpairs.py'), encoding='utf-8').read(); PAIRS = ap.split('PAIRS = """', 1)[1].split('"""', 1)[0]
    from _env import GAME, boot
    from playwright.async_api import async_playwright
    from strup import Strup
    G = GAME + ('' if 'no3d' in GAME else ',no3d') + ('' if a.uten_dybde or 'dybde2' in GAME else ',dybde2'); path = os.path.abspath(a.fil)
    had = set()
    if os.path.exists(path): had = {(r['a'], r['b'], r['bat']) for r in map(json.loads, open(path, encoding='utf-8'))}
    boats = a.bat.split(',') if a.bat else BOATS; errs = []
    async with async_playwright() as p:
        br = await p.chromium.launch(); strup = Strup(await br.new_browser_cdp_session())

        async def page():
            pg = await (await br.new_context(viewport={'width': 1280, 'height': 800})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200])); await boot(pg, G)
            await pg.evaluate(ns['SETUP'], ['kyst21', 0, True])
            for f in ('benkobs.js', 'benk.js'): await pg.evaluate(open(os.path.join(HERE, f), encoding='utf-8').read())
            await pg.evaluate("() => { BK.ny = true; }")
            if a.strupet: await strup.on(4)   # (the workers too, strup.py)
            return pg
        pg = await page(); P = await pg.evaluate(PAIRS, 3)
        if a.lange: P = P[-4:] + BYER
        if a.bare: P = [x.split('>') for x in a.bare.split(',')]
        if a.hver > 1: P = P[::a.hver]
        if a.dele: i, n = (int(v) for v in a.dele.split('/')); P = [q for j, q in enumerate(P) if j // 8 % n == i - 1]   # (eight after one another, from the same place or the next: they share the map)
        print('%d par, båter %s' % (len(P), boats), flush=True); k = 0; t0 = time.time()
        for x, y in P:
            for bt in boats:
                if (x, y, bt) in had: continue
                if k and k % 32 == 0: await pg.context.close(); pg = await page()   # (the page would hold the whole coast)
                t = time.time(); k += 1
                try: r = await asyncio.wait_for(pg.evaluate(ONE, [x, y, bt, a.strupet or a.vist]), a.secs)
                except Exception as e:
                    r = {'why': 'feil: ' + (str(e)[:200] or type(e).__name__), 'cause': 'tid' if isinstance(e, asyncio.TimeoutError) else 'feil'}
                    try: await pg.context.close()
                    except Exception: pass
                    pg = await page()
                r.update({'a': x, 'b': y, 'bat': bt, 's': round(time.time() - t, 1)})
                with open(path, 'a', encoding='utf-8') as f: f.write(json.dumps(r, ensure_ascii=False) + '\n')
                if r.get('why') or a.lange or a.bare: print('%s>%s %s: %s' % (x, y, r.get('type', bt), ('%s (%s) %s ms' % (r['why'][:110], r.get('cause'), r.get('ms'))) if r.get('why') else r.get('skip') or '%.1f nm %d ms %s %s' % (r['nm'], r['ms'], r.get('led') or '', r['st'])), flush=True)
        await br.close()
    print('ferdig %d på %.0f min, sidefeil %s' % (k, (time.time() - t0) / 60, errs[:3]), flush=True)


def rapport(files):
    R = {}
    for f in files:
        for l in open(f, encoding='utf-8'):
            r = json.loads(l); R[(r['a'], r['b'], r['bat'])] = r   # (a later line stands)
    print('| Båt | par | med grense | rute | uten vei | lengre enn 25 km | ms median | ms 90 % | ms lengst |\n|---|---|---|---|---|---|---|---|---|')
    for bt in BOATS:
        X = [r for r in R.values() if r['bat'] == bt]; ok = [r for r in X if r.get('nm')]; ms = sorted(r['ms'] for r in ok)
        if X: print('| %s | %d | %d | %d | %d | %d | %s | %s | %s |' % (bt, len(X), sum(1 for r in X if r.get('skip')), len(ok), sum(1 for r in X if r.get('why')), sum(1 for r in ok if r['air'] * 1.852 > 25), ms[len(ms) // 2] if ms else '–', ms[int(len(ms) * .9)] if ms else '–', ms[-1] if ms else '–'))
    F = [r for r in R.values() if r.get('why')]; print('\nUten vei: %d, %s\n' % (len(F), dict(collections.Counter(r.get('cause') for r in F))))
    for r in sorted(F, key=lambda r: (r['a'], r['b'])): print('- %s > %s, %s: %s' % (r['a'], r['b'], r.get('type', r['bat']), r['why'][:140]))
    v = [r['nm'] / r['air'] for r in R.values() if r.get('nm') and r['air'] > 1]
    if v: print('\nVei mot luftlinje: median %.2f, lengst %.1f' % (statistics.median(v), max(v)))


def til_nettet(files, secs=150):
    """The pairs the net should have a way of its own for (tools/leia/led.py kaipar): where the way over it is over 4 % and 0.3 nautical miles longer than one that is
    known for the same two places (the other way round, or a bigger boat's), and where none was found or it took over `secs`: [[from, to, boat] ...], with the
    boat and the direction of the known way"""
    R = {}; out = {}; T = {}   # (T: which boat «størst» is at a pair; a search that ran out of time does not say)
    for f in files:
        for l in open(f, encoding='utf-8'):
            r = json.loads(l); r['i'] = BOATS.index(r['bat']); R[(r['a'], r['b'], r['bat'])] = r; T.setdefault((*sorted((r['a'], r['b'])), r['bat']), r.get('type')) or T.update({(*sorted((r['a'], r['b'])), r['bat']): r.get('type')})
    N = json.load(open(os.path.join(ROOT, 'src', 'data', 'innseiling.json'), encoding='utf-8')).get('naboer', {})   # (grenser.py --naboer, before this: a place she is shut in at gets no way of its own)
    for (a, b, bt), r in R.items():
        if r.get('type') in N.get(a, {}) or r.get('type') in N.get(b, {}): continue
        if r.get('why'): out.setdefault((*sorted((a, b)), bt), (0, [a, b, T.get((*sorted((a, b)), bt)) or bt])); continue
        if not r.get('nm'): continue
        K = [q for x, y in ((a, b), (b, a)) for u in BOATS if (q := R.get((x, y, u))) and q.get('nm') and (u == bt or r['i'] < q['i'] < 3)]; q = min(K, key=lambda q: q['nm'])
        if r.get('led') and r['nm'] > q['nm'] * 1.04 + 0.3: out.setdefault((*sorted((a, b)), q['bat']), (q['nm'], [q['a'], q['b'], q['type']]))
        elif r['s'] > secs: out.setdefault((*sorted((a, b)), bt), (r['nm'], [a, b, r['type']]))
    # (a bigger boat's way is open to the smaller too: hers only where it is clearly shorter)
    return sorted(j for (a, b, bt), (nm, j) in out.items() if not any(n and nm > n * 0.96 for u in BOATS[BOATS.index(bt) + 1:3] if (n := out.get((a, b, u), (0,))[0])))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('fil', nargs='?'); ap.add_argument('--del', dest='dele', default=''); ap.add_argument('--bat', default=''); ap.add_argument('--lange', action='store_true'); ap.add_argument('--bare', default='')
    ap.add_argument('--hver', type=int, default=1); ap.add_argument('--uten-dybde', action='store_true'); ap.add_argument('--strupet', action='store_true'); ap.add_argument('--vist', action='store_true'); ap.add_argument('--secs', type=int, default=240); ap.add_argument('--rapport', nargs='+'); ap.add_argument('--til-nettet', nargs='+')
    a = ap.parse_args()
    if a.rapport: return rapport(a.rapport)
    if a.til_nettet: return print('[' + ',\n'.join(json.dumps(j, ensure_ascii=False) for j in til_nettet(a.til_nettet)) + ']')
    if not a.fil: ap.error('FILE.jsonl is missing')
    asyncio.run(run(a))


if __name__ == '__main__': main()
