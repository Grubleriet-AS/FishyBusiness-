"""D4-1b no. 7, how an ocean vessel's trip ends, in the real game with the game closed, at three places along the coast:
  diesel   the 45-metre autoliner with her lines out and fuel for some days more. Before: she turned with a day's fuel to spare past the
           straight way to the nearest plant, with the lines still to haul, and ran dry.
  kroker   the same with no hooks left to change with and the line half worn. Before: she fished on till the lenker broke.
  sno      the snow crab vessel (from the north) with fuel for some days more.
Said for each: the lenker or pots lost, the hours adrift with an empty tank, what is landed, where she is in the end and what the plan says.
  KYST_LITE=1 KYST_DIST=<bygg> python3 tests/driftsplan4/planhavtur.py [--dager 16] [--prov diesel,kroker,sno] [--sted nord]"""
import argparse, asyncio, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..')); sys.path.insert(0, os.path.dirname(__file__))
from playwright.async_api import async_playwright
import _planlab as LAB
from _env import boot
from plandekning import HAV

JS = """async J => { const w0 = performance.now(); LAB.fresh(J.seed, Math.round((Date.UTC(...J.date) - EPOCH) / 6e4)); const t = J.how === 'sno' ? 'snokrabbe' : 'autoliner', rig = J.how === 'sno' ? 'teiner' : 'line';
  const M = LAB.plantAt(J.la, J.lo, t); S.home = M.id; LAB.seedRnd(5); LAB.boat(t, M.id, false, true); S.me = 'ashore'; const n = LAB.gear(rig); Math.random = LAB.NAT; S.cash = 2e7;
  const pl = await LAB.plan(rig, M.id, natP(J.gla, J.glo), true); if (pl.why || !S.ops) return {M:M.name, why:pl.why || '?'}; const o = S.ops; plan2Start(o); LAB.count(); const T0 = S.t, n0 = S.stats.trips;
  const own = () => (S.pgear.lines.auto ? S.pgear.lines.auto.n : 0) + (S.pgear.pots.sno || 0) + mySets().filter(s => !s.lost).reduce((a, s) => a + s.n, 0); const all = own(); let dry = 0, port = 0, lost = 0, at = null, cond = 1, landed = null; const tr = [];
  for (let h = 0; h < J.days * 24; h += 2){
    if (h === 48){ const b = S.boat; if (J.how === 'kroker'){ S.pgear.hooks = 0; for (const s of S.sets) s.cond = 0.6; const L = autoL(S.pgear); if (L.n) L.cond = 0.6; } else { const L = tripLeft(b); b.fuel = J.fuel; at = [Math.round(b.fuel), Math.round(L.home ? L.home.km : 0), Math.round(kmTrue(b.pos, portById(o.M).p))]; } }
    const r = await LAB.play(120, 'closed', 5); if (r.left) return {M:M.name, why:'spilles ikke ferdig'}; const b = S.boat; if (b.fuel <= 1) dry += 2; if (b.status === 'port') port += 2; if (landed == null && h > 48 && b.status === 'port') landed = Math.round(h / 2.4) / 10; if (J.how === 'kroker') cond = Math.min(cond, ...S.sets.filter(s => s.kind === 'line' && !s.lost).map(s => s.cond));
    if (J.dbg) tr.push([h, b.status, S.plan ? S.plan.opsK : '-', Math.round(b.fuel), mySets().length, own(), Math.round(holdTotal()), (o.run && o.run.day ? (o.run.day.why || [''])[0].slice(0, 70) : ''), o.run && o.run.wait ? o.run.wait.no.slice(0, 90) : ''].join(' | ')); }
  const A = LAB.answer(S.cur, J.days), left = own(); return {M:M.name, how:J.how, mistet:all - left, av:all, tomt:dry, kai:port, inne:landed, sjo:mySets().length, turer:S.stats.trips - n0, tonn:Math.round((A.landed || 0) / 100) / 10, slitt:J.how === 'kroker' ? Math.round(cond * 100) : undefined, at, st:S.boat.status, diesel:Math.round(S.boat.fuel), vent:o.run && o.run.wait && o.run.wait.no, on:o.on, tr:J.dbg ? tr : undefined, s:Math.round((performance.now() - w0) / 100) / 10}; }"""

async def main():
    a = argparse.ArgumentParser(); a.add_argument('--dager', type=int, default=16); a.add_argument('--prov', default='diesel,kroker,sno'); a.add_argument('--sted'); a.add_argument('--fro', type=int, default=5); a.add_argument('--diesel', type=float, default=22000); a.add_argument('--dato', default='2028-03-06'); a.add_argument('--dbg', action='store_true'); a.add_argument('--arb', type=int, default=3); A = a.parse_args(); y, m, d = map(int, A.dato.split('-')); errs, t0 = [], time.time()
    async with async_playwright() as p:
        jobs = [(k, w, h) for h in A.prov.split(',') for k, w in HAV['snokrabbe' if h == 'sno' else 'autoliner'].items() if not A.sted or k in A.sted.split(',')]; it = iter(jobs); out = []
        async def work():
            b, pg = await LAB.page(p, errs, boot)
            for k, w, h in it:
                r = await pg.evaluate(JS, dict(la=w[0], lo=w[1], gla=w[2], glo=w[3], days=A.dager, how=h, fuel=A.diesel * (2 if h == 'sno' else 1), seed=A.fro, dbg=A.dbg, date=[y, m - 1, d, 6])); out.append((k + ' ' + h, r)); print(k, h, json.dumps(r, ensure_ascii=False)[:20000 if A.dbg else 700], flush=True)
            await b.close()
        await asyncio.gather(*[work() for _ in range(min(A.arb, len(jobs)))])
    bad = [k for k, r in out if r.get('why') or r.get('tomt') or r.get('mistet', 0) > r.get('av', 0) * 0.13 or r.get('inne') is None]
    print('OK  ' if out and not bad else 'FEIL', 'turen avsluttes i tide: ingen tom tank, og redskapet er med inn', bad); print('sidefeil', errs[:5], f'{time.time() - t0:.0f} s')
asyncio.run(main())
