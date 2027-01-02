"""D4-1b no. 6, the plan and her people, in the real game with the game closed for three days, at places along the coast:
  slutter  the skipper signs off with two hands left aboard (sjark). Before: the plan stopped and she lay at the quay.
  vakt     a 15-metre boat round the clock with four aboard, and one of them hurt and ashore. Before: the watches ended, and the plan went on
           round the clock with nobody resting.
  vaktslutt  the same boat, and the fourth signs off for good.
  tre      the same boat with three from the first day: what the plan earns, and how worn out they get.
  dag      the same boat with the plan the game makes for three aboard, nobody leaves: nothing is to change here.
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
    // (the same boat, gear and places twice: with you on her all the way, and with you back on the 15-metre boat as soon as the making has begun)
    const shape = o => o && {err:o.err || null, mottak:o.M, hjem:o.home, plasser:o.places.map(q => [q.k, +q.x.toFixed(2), +q.y.toFixed(2), q.n || 0]), rytme:o.rhythm, veier:Object.keys(o.legs || {}).length};
    const one = async away => { start(); S.cash = 5e5; const M = await mk('kyst15', 'line', false), A = S.cur, crewA = S.crew.map(c => [c.sk || false, c.mate || false]); const v = newVesselObj('plastsjark', M.id, null); LAB.follow(v.id); await mk('plastsjark', 'garn', false); const B = v.id; LAB.follow(B);
      const real = window.plan3Make; if (away) window.plan3Make = (o, cb) => { const p = real(o, e => setTimeout(() => { LAB.follow(B); cb(e); }, 0)); LAB.follow(A); return p; };
      let pl; try { pl = await LAB.plan('garn', M.id, null, false); } finally { window.plan3Make = real; } LAB.follow(B); const r = Object.assign({M:M.name, why:pl.why || null, laget:!!(S.ops && plan2Made(S.ops))}, shape(S.ops)); LAB.follow(A); r.andre = JSON.stringify(S.crew.map(c => [c.sk || false, c.mate || false])) === JSON.stringify(crewA); return r; };
    const a = await one(false), b = await one(true), same = JSON.stringify(a) === JSON.stringify(b); return {M:a.M, how:J.how, likt:same, laget:b.laget, uten:a, bytte:same ? undefined : b, on:same && b.laget, turer:9, s:Math.round((performance.now() - w0) / 100) / 10}; }
  const t = J.how !== 'slutter' ? 'kyst15' : 'sjark', rig = 'garn', M = await mk(t, rig, false), pl = await LAB.plan(rig, M.id, null, false); if (pl.why || !S.ops) return {M:M.name, why:pl.why || '?'};
  const o = S.ops; const four = /^(vakt|fire)/.test(J.how); S.crew = S.crew.slice(0, four ? 4 : 3); if (four){ o.rhythm = 'watch'; o.land.when = 'full'; o.made = {key:plan2Key(o), t:S.t}; } if (J.how === 'dag'){ plan3Derive(o); o.made = {key:plan2Key(o), t:S.t}; } plan2Start(o);
  LAB.count(); const T0 = S.t, n0 = S.stats.trips, kr0 = S.cash; let left = null, tired = 0, still = 0; const L0 = S.book ? S.book.length : 0, tr = []; let pi = null;
  for (let h = 0; h < J.days * 24; h++){ if (h === 20){ if (J.how === 'slutter') crewQuit(crewSkipper()); else if (J.how === 'vaktslutt') crewQuit(S.crew[3]); else if (J.how === 'vakt'){ const c = S.crew[3]; c.off = true; c.offUntil = S.t + 30 * 1440; } left = S.crew.length; }
    const r = await LAB.play(60, 'closed', 5); if (r.left) return {M:M.name, why:'spilles ikke ferdig'}; { const pl = S.plan; if (J.dbg) tr.push([h, S.boat.status, pl ? pl.opsK + (pl.returning ? 'R' : '') + (pl.cut || '') : '-', (o.run && o.run.day ? o.run.day.steps.map(x => x.k).join('.') : ''), Math.round(holdTotal()), Math.round(S.cash - kr0), Math.max(...S.crew.map(c => Math.round(c.fatigue)))].join(' ')); } tired = Math.max(tired, ...S.crew.filter(c => !c.off).map(c => c.fatigue)); if (h > 20 && S.boat.status === 'port') still++; }
  const A = LAB.answer(S.cur, J.days); return {M:M.name, how:J.how, igjen:left, on:o.on, stop:o.stop && o.stop.k, turer:S.stats.trips - n0, kg:Math.round(A.landed || 0), kr:Math.round(S.cash - kr0), slitneste:Math.round(tired), kai:still, sk:(crewSkipper() || {}).name || null, mt:(crewMate() || {}).name || null, log:(o.log || []).filter(e => /utnevn|stoppet/.test(e.no)).map(e => e.no).slice(-2), tr:J.dbg ? tr : undefined, dbg:J.dbg ? (o.log || []).map(e => Math.round((e.t - T0) / 6) / 10 + ' ' + e.no).slice(-40) : undefined, vent:o.run && o.run.wait && o.run.wait.no, s:Math.round((performance.now() - w0) / 100) / 10}; }"""

async def main():
    a = argparse.ArgumentParser(); a.add_argument('--dager', type=int, default=3); a.add_argument('--prov', default='slutter,vakt,bytte'); a.add_argument('--sted'); a.add_argument('--dato', default='2028-06-05'); a.add_argument('--dbg', action='store_true'); a.add_argument('--arb', type=int, default=3); A = a.parse_args(); y, m, d = map(int, A.dato.split('-')); errs, t0 = [], time.time()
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
