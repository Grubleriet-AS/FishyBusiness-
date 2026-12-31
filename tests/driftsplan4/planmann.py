"""D4-1b no. 6, the plan and her people, in the real game with the game closed for three days, at places along the coast:
  slutter  the skipper signs off with two hands left aboard (sjark). Before: the plan stopped and she lay at the quay.
  vakt     a 15-metre boat round the clock with four aboard, and one of them hurt and ashore. Before: the watches ended, and the plan went on
           round the clock with nobody resting.
  bytte    the plan made for a second boat while you go back to the first in the middle of it. The places, the plant and the ways are to be
           those of the same plan made with you on her.
  KYST_LITE=1 KYST_DIST=<bygg> python3 tests/driftsplan4/planmann.py [--dager 3] [--prov slutter,vakt,bytte]"""
import argparse, asyncio, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..')); sys.path.insert(0, os.path.dirname(__file__))
from playwright.async_api import async_playwright
import _planlab as LAB
from _env import boot

WHERE = {'Mandal': (58.0, 7.45), 'Frøya': (63.7, 8.7), 'Senja': (69.5, 17.3)}
JS = """async J => { const w0 = performance.now(), start = () => LAB.fresh(5, Math.round((Date.UTC(...J.date) - EPOCH) / 6e4));
  const mk = async (t, rig, me) => { const M = LAB.plantAt(J.la, J.lo, t); S.home = M.id; LAB.seedRnd(5); LAB.boat(t, M.id, me, true); S.me = me ? S.cur : 'ashore'; LAB.gear(rig); Math.random = LAB.NAT; return M; };
  start(); S.cash = 5e5;
  if (J.how === 'bytte'){
    const shape = o => ({M:o.M, home:o.home, rig:o.rig, places:o.places.map(q => [q.k, +q.x.toFixed(3), +q.y.toFixed(3), q.n || 0]), legs:Object.fromEntries(Object.entries(o.legs || {}).map(([k, L]) => [k, L.none ? 'ingen' : L.d]))});
    const one = async away => { start(); S.cash = 5e5; LAB.seedRnd(5); await mk('kyst15', 'line', true); const A = S.cur, v = newVesselObj('plastsjark', S.home, null); LAB.follow(v.id); await mk('plastsjark', 'garn', false);
      const M = portById(S.home); await mapNeed(M.p, 20).catch(() => {}); const o = S.ops = plan3New(null, 'garn', {}); const pl = plan3Spot ? null : null; return {A, B:v.id, o}; };
    return {why:'ikke skrevet'}; }
  const t = J.how !== 'slutter' ? 'kyst15' : 'sjark', rig = 'garn', M = await mk(t, rig, false), pl = await LAB.plan(rig, M.id, null, false); if (pl.why || !S.ops) return {M:M.name, why:pl.why || '?'};
  const o = S.ops; { const W = window.plan2Note; if (J.dbg && !window.NOTE0){ window.NOTE0 = W; } } S.crew = S.crew.slice(0, J.how === 'vakt' || J.how === 'fire' ? 4 : 3); if (J.how === 'vakt' || J.how === 'fire'){ o.rhythm = 'watch'; o.land.when = 'full'; o.made = {key:plan2Key(o), t:S.t}; } plan2Start(o);
  LAB.count(); const T0 = S.t, n0 = S.stats.trips, kr0 = S.cash; let left = null, tired = 0, still = 0; const L0 = S.book ? S.book.length : 0, tr = []; let pi = null;
  for (let h = 0; h < J.days * 24; h++){ if (h === 20){ if (J.how === 'slutter') crewQuit(crewSkipper()); else if (J.how === 'vakt'){ const c = S.crew[3]; c.off = true; c.offUntil = S.t + 30 * 1440; } left = S.crew.length; }
    const r = await LAB.play(60, 'closed', 5); if (r.left) return {M:M.name, why:'spilles ikke ferdig'}; { const pl = S.plan; if (J.dbg) tr.push([h, S.boat.status, pl ? pl.opsK + (pl.returning ? 'R' : '') + (pl.cut || '') : '-', (o.run && o.run.day ? o.run.day.steps.map(x => x.k).join('.') : ''), Math.round(holdTotal()), Math.round(S.cash - kr0), Math.max(...S.crew.map(c => Math.round(c.fatigue)))].join(' ')); } tired = Math.max(tired, ...S.crew.filter(c => !c.off).map(c => c.fatigue)); if (h > 20 && S.boat.status === 'port') still++; }
  const A = LAB.answer(S.cur, J.days); return {M:M.name, how:J.how, igjen:left, on:o.on, stop:o.stop && o.stop.k, turer:S.stats.trips - n0, kg:Math.round(A.kg || 0), kr:Math.round(S.cash - kr0), slitneste:Math.round(tired), kai:still, sk:(crewSkipper() || {}).name || null, mt:(crewMate() || {}).name || null, log:(o.log || []).filter(e => /utnevn|stoppet/.test(e.no)).map(e => e.no).slice(-2), tr:J.dbg ? tr : undefined, dbg:J.dbg ? (o.log || []).map(e => Math.round((e.t - T0) / 6) / 10 + ' ' + e.no).slice(-40) : undefined, vent:o.run && o.run.wait && o.run.wait.no, s:Math.round((performance.now() - w0) / 100) / 10}; }"""

async def main():
    a = argparse.ArgumentParser(); a.add_argument('--dager', type=int, default=3); a.add_argument('--prov', default='slutter,vakt'); a.add_argument('--sted'); a.add_argument('--dato', default='2028-06-05'); a.add_argument('--dbg', action='store_true'); a.add_argument('--arb', type=int, default=3); A = a.parse_args(); y, m, d = map(int, A.dato.split('-')); errs, t0 = [], time.time()
    async with async_playwright() as p:
        it = iter([(k, v, h) for h in A.prov.split(',') for k, v in WHERE.items() if not A.sted or k in A.sted.split(',')]); out = []
        async def work():
            b, pg = await LAB.page(p, errs, boot)
            for k, (la, lo), h in it:
                r = await pg.evaluate(JS, dict(la=la, lo=lo, days=A.dager, how=h, dbg=A.dbg, date=[y, m - 1, d, 3])); out.append((k + ' ' + h, r)); print(k, h, json.dumps(r, ensure_ascii=False)[:9000 if A.dbg else 700], flush=True)
            await b.close()
        await asyncio.gather(*[work() for _ in range(A.arb)])
    bad = [k for k, r in out if r.get('why') or not r.get('on') or r.get('turer', 0) < 2 or r.get('slitneste', 0) >= 95]
    print('OK  ' if out and not bad else 'FEIL', 'planen går videre med folkene som er igjen, og de får hvile', bad); print('sidefeil', errs[:5], f'{time.time() - t0:.0f} s')
asyncio.run(main())
