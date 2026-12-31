"""D4-1b no. 5: a boat whose plan stands on «Finner veien …» for good. Two ways she got there, at places along the coast with the real chart:
on the land (jigging, run back up over an islet; or left lying in the shallows), and one of the plan's places with no way to it (the search is
made to answer no for that place, the rest is the game's own). The game is closed for three days. Printed: how far she was moved, the hours it waited for
a way, the trips and the kilos, and what the plan said.
  KYST_LITE=1 KYST_DIST=<bygg> python3 tests/driftsplan4/planveien.py [--baat trebat] [--dager 3] [--sted Mandal,Senja]"""
import argparse, asyncio, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..')); sys.path.insert(0, os.path.dirname(__file__))
from playwright.async_api import async_playwright
from _env import boot
import _planlab as LAB

WHERE = {'Mandal': (58.0, 7.45), 'Frøya': (63.7, 8.7), 'Senja': (69.5, 17.3)}
JS = """async J => { const w0 = performance.now(); LAB.fresh(5, Math.round((Date.UTC(2028, 5, 5, 3) - EPOCH) / 6e4));
  const M = LAB.plantAt(J.la, J.lo, J.t); LAB.seedRnd(5); S.home = M.id; LAB.boat(J.t, M.id, true, false, 1); LAB.gear('juksa'); Math.random = LAB.NAT; S.energy = 100; S.cash = 50000;
  const pl = await LAB.plan('juksa', M.id, null, false); if (pl.why || !S.ops) return {M:M.name, why:pl.why || '?'};
  const b = S.boat, o = S.ops, P = o.places[0]; await mapNeed(P, 14).catch(() => {});
  // the nearest land between d[0] and d[1] km inside the shore, from the sea place outwards
  const landAt = d => { for (let r = 0.2; r < 14; r += 0.05) for (let k = 0; k < 48; k++){ const q = {x:P.x + Math.cos(k / 48 * 2 * Math.PI) * r, y:P.y + Math.sin(k / 48 * 2 * Math.PI) * r}; try { if (isLand(q) && coastDist(q) >= d[0] && coastDist(q) < d[1]) return q; } catch (e){} } return null; };
  let at = null; plan2Start(o);
  if (J.how === 'land'){ at = landAt([0.03, 0.1]); if (!at) return {M:M.name, why:'fant ikke land'}; b.pos = {x:at.x, y:at.y}; b.port = null; b.status = 'idle'; o.run = {day:null, i:0, trip:null, wait:null, replan:true}; o.hold = 0; }
  else { const p = o.places[J.i % o.places.length], real = window.leiaRoute, to = q => q && Math.hypot(q.x - p.x, q.y - p.y) < 0.05; window.leiaRoute = async (a, b, ap, bp, x) => (!ap && to(a)) || (!bp && to(b)) ? {why:['Fant ingen rute dit.', 'Found no route there.']} : real(a, b, ap, bp, x); window.BACK = () => { window.leiaRoute = real; }; o.legs = {}; at = {x:p.x, y:p.y}; J.p = p.id; }
  LAB.count(); const t0 = S.t, n0 = S.stats.trips; let way = 0, moved = null, n = 0; const seen = [];
  for (let h = 0; h < J.days * 24; h++){ const r = await LAB.play(60, 'closed', 5); if (r.left) return {M:M.name, why:'spilles ikke ferdig'}; const w = o.run && o.run.wait; n++;
    if (w && /Finner veien/.test(w.no) && !S.plan) way++; if (moved == null && J.how === 'land' && dist(b.pos, at) > 0.02) moved = [(S.t - t0) / 60, +dist(b.pos, at).toFixed(2)]; const no = w && w.no.replace(/[0-9]+[:,][0-9]+/g, ''); if (no && !seen.includes(no)) seen.push(no); }
  if (window.BACK){ window.BACK(); window.BACK = null; } const A = LAB.answer(S.cur, J.days); return {M:M.name, how:J.how, land:J.how === 'land', moved, way, ut:S.stats.trips - n0, trips:A.trips, kr:Math.round(S.cash - 50000), on:o.on, log:(o.log || []).filter(e => /dro henne|ingen vei/.test(e.no)).map(e => e.no).slice(0, 2), sk:[...new Set(((o.run && o.run.day && o.run.day.skipped) || []).map(x => x.no))].slice(0, 3), seen:seen.slice(0, 4), s:Math.round((performance.now() - w0) / 100) / 10}; }"""

async def main():
    a = argparse.ArgumentParser(); a.add_argument('--baat', default='trebat'); a.add_argument('--dager', type=int, default=3); a.add_argument('--sted'); a.add_argument('--arb', type=int, default=2); A = a.parse_args(); errs, t0 = [], time.time()
    async with async_playwright() as p:
        it = iter([(k, v, h) for h in ('land', 'plass') for k, v in WHERE.items() if not A.sted or k in A.sted.split(',')]); out = []
        async def work():
            b, pg = await LAB.page(p, errs, boot)
            for k, (la, lo), h in it:
                r = await pg.evaluate(JS, dict(la=la, lo=lo, t=A.baat, days=A.dager, how=h, i=0)); out.append((k + ' ' + h, r)); print(k, h, json.dumps(r, ensure_ascii=False)[:900], flush=True)
            await b.close()
        await asyncio.gather(*[work() for _ in range(A.arb)])
    bad = [k for k, r in out if r.get('why') or r.get('way', 99) > 2 or r.get('ut', 0) < 2]
    print('OK  ' if out and not bad else 'FEIL', 'båten kommer løs, plassen uten vei utelates, og planen går videre på alle stedene', bad); print('sidefeil', errs[:5], f'{time.time() - t0:.0f} s')
asyncio.run(main())
