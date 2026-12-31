# Driftsplan 4, D4-1a (docs/planer/driftsplan-4.md, 30.12.2026): the operations plan as it is, with every boat for sale and every gear she
# can have, at three places along the coast, seven game days, open and closed. A measurement to be read, not a check of the game: one line
# a boat and gear, and everything in tests/out/plandekning-<name>.json. Two things are checks and print OK/FEIL: the books (S.cash moves
# only by bookAll, the cod landed is all accounted for on the quota, _planlab.py), and that every run was played to its end.
#   KYST_DIST=<whole coast> python3 tests/driftsplan4/plandekning.py [--navn dagens] [--dager 7] [--baat sjark,kyst15] [--redskap line] [--sted nord]
#                                                        [--fro 5,6] [--modus closed,open] [--dato 2028-03-06] [--arb 3]
# The boats sail as an idle player has them: a boat with room for a crew of two or more on her own with a skipper and a mate and a right of
# her length, you ashore; a boat with room for one with you aboard, in the open group. As much gear as she has room for. The crew's
# sickness and days off are out (chance, not the plan's). Needs the whole coast in the build (tools/map/release.py, game.py).
import argparse, asyncio, itertools, json, os, statistics as st, sys, time
os.environ.setdefault('KYST_LITE', '1')

from playwright.async_api import async_playwright
import _planlab as LAB   # (first: it puts tests/ on the path)
from _env import boot, OUT
PLACES = {'sor': (60.393, 5.312), 'midt': (67.285, 14.38), 'nord': (70.664, 23.68)}
# the ocean vessels where havplantest sails them: the plant, and the ground the ring is looked for round
HAV = {'autoliner': {'nord': (70.3, 19.0, 71.0, 17.0), 'midt': (62.47, 6.15, 62.9, 5.2), 'sor': (58.45, 5.99, 58.25, 4.9)}, 'snokrabbe': {'nord': (70.63, 29.72, 75.0, 34.0)}}

def args():
    a = argparse.ArgumentParser(); a.add_argument('--navn', default='dagens'); a.add_argument('--dager', type=int, default=7); a.add_argument('--baat'); a.add_argument('--redskap'); a.add_argument('--sted')
    a.add_argument('--fro', default='5'); a.add_argument('--modus', default='closed,open'); a.add_argument('--dato', default='2028-03-06'); a.add_argument('--arb', type=int, default=3); a.add_argument('--uten', action='store_true', help='no right: the boat number two of a company, with what she may land all of'); a.add_argument('--mann', type=int, default=5, help='which hands: 105 are those of the second boat in planreder.py'); a.add_argument('--andel', type=float, help='the share of the gear she has room for: 0.25 of the 21-metre boat is 60 nets'); a.add_argument('--folk', help='hired hands aboard, 1,2,3 (else all she has bunks for)')
    return a.parse_args()

def unlike(v):
    """The fields that are not the same in all the starts v: every field any of them has, for one that is empty (LAB mark leaves it out) in the first and filled in a later is a difference too."""
    return sorted(q for q in set().union(*v) if len({z.get(q) for z in v}) > 1)


def selftest():
    """python3 tests/driftsplan4/plandekning.py --selftest: the check of the starts finds a field changed, filled in later and emptied later, and nothing in two that are alike."""
    bad = [(v, w) for v, w in (([{'a': 1}, {'a': 2}], ['a']), ([{'a': 1}, {'a': 1, 'ops.stop': 5}], ['ops.stop']), ([{'ops.stop': 5}, {}, {}], ['ops.stop']), ([{'a': 1}, {'a': 1}], []), ([{}, {}], [])) if unlike(v) != w]
    print('OK  ' if not bad else 'FEIL', 'kontrollen av startlagringen: endret, fylt senere, tømt senere og like', bad)


async def main():
    A = args(); y, m, d = map(int, A.dato.split('-')); pick = lambda v, s: not s or v in s.split(',')
    res, errs, t0 = [], [], time.time()
    async with async_playwright() as p:
        b, pg = await LAB.page(p, errs, boot)
        rigs = await pg.evaluate("Object.fromEntries(LAB.boats().map(t => [t, [LAB.rigsOf(t), VESSELS[t].crewMax, VESSELS[t].len]]))"); await b.close()
        jobs = []
        for sted in PLACES:
            if not pick(sted, A.sted): continue
            for t, (rr, crew, _) in rigs.items():
                if not pick(t, A.baat): continue
                if A.uten: rr = [r for r in rr if r != 'line'] + (['breiflabb'] if 'garn' in rr else []) + ['kveite'] + (['kreps'] if 'teiner' in rr else [])
                w = HAV.get(t, {}).get(sted) if t in HAV else PLACES[sted]
                if not w: continue
                for rig in rr:
                    if not pick(rig, A.redskap): continue
                    for fro in map(int, A.fro.split(',')):
                        for mode, folk in [(m, f) for m in A.modus.split(',') for f in (map(int, A.folk.split(',')) if A.folk else [None])]:
                            if folk and folk > crew: continue
                            jobs.append(dict(sted=sted, t=t, rig=rig, la=w[0], lo=w[1], gla=w[2] if len(w) > 2 else None, glo=w[3] if len(w) > 2 else None, me=crew < 2, crew=folk, share=A.andel, mann=A.mann, lic=not A.uten, mode=mode, seed=fro, days=A.dager, date=[y, m - 1, d, 3]))
        n = len(jobs); it = iter(jobs)
        async def worker():
            b, pg = await LAB.page(p, errs, boot); k = 0
            for J in it:
                # (a fresh page every 25th run: the map packs of three places and the runs before do not pile up)
                if k and k % 25 == 0: await b.close(); b, pg = await LAB.page(p, errs, boot)
                k += 1
                try: r = await asyncio.wait_for(pg.evaluate("J => LAB.job(J)", J), 420 if J["days"] <= 14 else 7000)
                except Exception as e: r = {'why': 'KRASJ: ' + str(e)[:300]}; await b.close(); b, pg = await LAB.page(p, errs, boot)
                res.append({**J, **r})
                if len(res) % 20 == 0: print(f'  {len(res)}/{n} etter {time.time() - t0:.0f} s', flush=True)
            await b.close()
        await asyncio.gather(*[worker() for _ in range(min(A.arb, n))])
    json.dump(res, open(os.path.join(OUT, f'plandekning-{A.navn}.json'), 'w'), ensure_ascii=False)
    print(f'{n} kjøringer på {time.time() - t0:.0f} s')
    bad = [r for r in res if r.get('books') and (abs(r['books']['cash']) > 0.01 or r['books']['cashErr'] or r['books']['qErr'])]
    print('OK  ' if not bad else 'FEIL', 'regnskapet: kassa endres bare av posteringene, og all torsk er gjort rede for', [(r['t'], r['rig'], r['sted'], r['books']) for r in bad[:4]])
    left = [r for r in res if r.get('left') or str(r.get('why', '')).startswith('KRASJ')]
    print('OK  ' if not left else 'FEIL', 'alle kjøringene er spilt til slutten', [(r['t'], r['rig'], r['sted'], r['mode'], r.get('left'), r.get('why')) for r in left[:4]])
    whole = [r for r in res if 'perDay' in r and not r.get('left')]
    odd = [r for r in whole if abs(r.get('odd') or 0) > 1 or abs(r['fishErr']) > 0.5]
    print('OK  ' if not odd else 'FEIL', 'fisken: alt som er tatt om bord, er landet, om bord ved slutten eller borte av en kjent grunn', [(r['t'], r['rig'], r['sted'], r['odd'], r['lost']) for r in odd[:4]])
    dry = [r for r in whole if r.get('empty') or r.get('adrift')]; print('OK  ' if not dry else 'FEIL', 'ingen båt går tom for drivstoff', [(r['t'], r['rig'], r['sted'], r['empty'], r['adrift']) for r in dry[:4]])
    stuck = [r for r in whole if (r.get('stillH') or 0) > 3]; print('OK  ' if not stuck else 'FEIL', 'redskapsarbeidet går framover (ingen står over 3 timer uten framgang)', len(stuck), [(r['t'], r['rig'], r['sted'], r.get('crew'), r['seed'], r['mode'], r['stillH']) for r in stuck[:12]])
    S0 = {}
    for r in whole: S0.setdefault((r['t'], r['rig'], r['sted'], r.get('crew')), []).append(r.get('start') or {})
    un = [(k, d) for k, v in S0.items() if (d := unlike(v))]; print('OK  ' if not un else 'FEIL', 'samme lagring ved starten i alle frø (bare flaksen er ulik)', len(un), 'av', len(S0), un[:4])
    pairs(whole)
    print('sidefeil', errs[:5])
    show(res); tapt(whole)

def netto(r):
    """The run's kroner, the same everywhere: without the festival's prizes, and less the gear the weather took that no radar has found (adrift at the
    end or gone for good). The hands bear a part of a loss through their share, so without it a boat that loses gear looks richer."""
    g = r.get('red') or {}; return r['net'] - r['book'].get('annet', 0) - g.get('kr', 0) + g.get('foundKr', 0)

def pairs(R):
    """Open against closed, the same start and seed, beside what luck alone does: the same boat closed with another seed."""
    pct = lambda a, b: abs(a - b) / max((abs(a) + abs(b)) / 2, 1) * 100; G = {}
    for r in R: G.setdefault((r['t'], r['rig'], r['sted'], r.get('crew')), {})[(r['mode'], r['seed'])] = r
    kr = netto
    P = [(g[('closed', s)], g[('open', s)]) for g in G.values() for s in {k[1] for k in g} if ('closed', s) in g and ('open', s) in g]
    if not P: return
    Q = [(a[1], b[1]) for g in G.values() for a, b in itertools.combinations([(k, x) for k, x in g.items() if k[0] == 'closed'], 2)]
    for nm, X in (('åpent mot lukket, samme frø', P), ('lukket mot lukket, ulikt frø', Q)):
        if not X: continue
        d = sorted(pct(kr(a), kr(b)) for a, b in X); far = max(X, key=lambda p: abs(kr(p[0]) - kr(p[1])))
        print(f"MÅLT {nm}: {len(X)} par, median {st.median(d):.1f} %, over 5 %: {sum(x > 5 for x in d)}, over 10 %: {sum(x > 10 for x in d)}, begge leverer: {sum(a['trips'] > 0 and b['trips'] > 0 for a, b in X)}, bare den ene: {sum((a['trips'] > 0) != (b['trips'] > 0) for a, b in X)}, ingen: {sum(not a['trips'] and not b['trips'] for a, b in X)}, størst: {far[0]['t']} {far[0]['rig']} {far[0]['sted']} {far[0]['net']} mot {far[1]['net']} kr")

def tapt(R):
    """The gear by kind and way to play: hauls in time, late with the weather to blame, late for other reasons, still standing over time at the
    end, adrift, lost; and the risk the weather was to the gear that stood (the sum of the hours' own, without the luck of the draw)."""
    G = {}
    for r in R:
        if r.get('red') and r['rig'] != 'juksa': G.setdefault((r['rig'], r['mode']), []).append(r)
    if G: print('\nredskap  måte    båter  trekk  i tide  sent, vær  sent, annet  timer for sent (vær)  står på overtid  driver nå  funnet  tapt for godt  tapt kr/døgn  risiko %/døgn i sjøen')
    for (k, m), v in sorted(G.items()):
        s = lambda f: sum(f(r) for r in v); h = s(lambda r: r['red']['h'])
        print(f"{k:8} {m:7} {len(v):5} {s(lambda r: r['hauls']):6} {s(lambda r: r['hauls'] - r['late']):7} {s(lambda r: r['lateWx']):10} {s(lambda r: r['late'] - r['lateWx']):12} {s(lambda r: r['lateH']):14} ({s(lambda r: r['wxH'])}) {s(lambda r: len(r['over'])):16} {s(lambda r: r['drift']):10} {s(lambda r: r['red'].get('found', 0)):7} {s(lambda r: r['red']['n'] - r['red'].get('found', 0) - r['drift']):14} {s(lambda r: r['red']['kr'] - r['red'].get('foundKr', 0) - r.get('driftKr', 0)) / s(lambda r: r['days']):13.0f} {100 * 24 * s(lambda r: r['red']['risk']) / max(h, 1):10.2f}")

def show(res):
    """One line a boat, gear and place: closed (the mean of the seeds), and the difference open against closed."""
    print('\nbåt         redskap  sted  tak   kr/døgn  åpent  tur  kg levert  fiske t/d  seil t/d  liter/d  trekk sene(maks)  sluppet kg  om bord  uten framgang t  stille t/d og hvorfor')
    order = lambda r: (list(PLACES).index(r['sted']), r['t'], r['rig'], r.get('crew') or 0)
    # (the prize from the skrei festival in March, 'annet', is luck, not the plan's)
    res = [{**x, 'perDay':netto(x) / x['days']} if 'perDay' in x and x.get('book') else x for x in res]
    seen = []
    for r in sorted(res, key=order):
        k = (r['t'], r['rig'], r['sted']); f = r.get('crew')
        if (k, f) in seen: continue
        seen.append((k, f)); C = [x for x in res if (x['t'], x['rig'], x['sted'], x.get('crew')) == (*k, f) and x['mode'] == 'closed'] or [r]; O = [x for x in res if (x['t'], x['rig'], x['sted'], x.get('crew')) == (*k, f) and x['mode'] == 'open']
        ok = [x for x in C if 'perDay' in x and not x.get('left')]   # (a run not played to its end is counted by itself above, never in a mean)
        if not ok: print(f"{k[0]:11} {k[1]:8} {k[2]:5} INGEN PLAN: {C[0].get('why')}"); continue
        D = C[0]['days']; av = lambda f: st.mean(f(x) for x in ok); net = av(lambda x: x['perDay']); oo = [x['perDay'] for x in O if 'perDay' in x and not x.get('left')]
        wait = {}
        for x in ok:
            for s, h in x['state'].items():
                if s not in ('sea', 'act', 'g:landing', 'g:shift', 'g:busy'): wait[s] = wait.get(s, 0) + h / len(ok) / D
        w = ', '.join(f'{s} {h:.1f}' for s, h in sorted(wait.items(), key=lambda z: -z[1])[:5] if h >= 0.05)
        stop = [z[1] for x in ok for z in x['stops']]
        diff = f'{100 * (st.mean(oo) - net) / net:+.0f} %' if oo and abs(net) > 1 else '-'
        print(f"{k[0]:11} {k[1]:8} {k[2]:5} {ok[0]['n']:4}{f' ({f} leid)' if f else ''} {net:9.0f} {diff:>6} {av(lambda x: x['trips']):4.1f} {av(lambda x: x['landed']):9.0f} {av(lambda x: x['fishH']) / D:9.1f} {av(lambda x: x['sailH']) / D:9.1f} {av(lambda x: x['liters']) / D:8.0f} {av(lambda x: x['hauls']):6.0f} {av(lambda x: x['late']):4.0f}({max(x['lateMax'] for x in ok):.0f}) {av(lambda x: x.get('relKg', 0)):10.0f} {av(lambda x: x.get('hold1', 0)):8.0f} {max(x.get('stillH', 0) for x in ok):8.1f}  {w}" + (f'  STOPP {stop}' if stop else '') + ('' if all(x['on'] for x in ok) else '  AV'))

if __name__ == '__main__': selftest() if '--selftest' in sys.argv else asyncio.run(main())
