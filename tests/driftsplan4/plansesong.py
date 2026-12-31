"""D4-1b, the monkfish's closed season (høstingsforskriften § 39) in the real game with the game closed: a 15-metre boat with monkfish nets and
a plan made on 12 December, played for 14 days at places north of 62° N, and one south of it, where nothing closes. Before: the plan went out
every day after the 20th, was told no at the field and sailed home. After: she hauls what stands, waits at the quay and says when it opens.
  KYST_LITE=1 KYST_DIST=<bygg> python3 tests/driftsplan4/plansesong.py [--dager 14] [--sted Frøya] [--dato 2028-12-12]"""
import argparse, asyncio, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..')); sys.path.insert(0, os.path.dirname(__file__))
from playwright.async_api import async_playwright
import _planlab as LAB
from _env import boot

WHERE = {'Mandal': (58.0, 7.45), 'Frøya': (63.7, 8.7), 'Senja': (69.5, 17.3), 'Båtsfjord': (70.63, 29.7)}
JS = """async J => { const w0 = performance.now(); LAB.fresh(5, Math.round((Date.UTC(...J.date) - EPOCH) / 6e4)); S.cash = 5e5;
  const M = LAB.plantAt(J.la, J.lo, 'kyst15'); S.home = M.id; LAB.seedRnd(5); LAB.boat('kyst15', M.id, false, true); S.me = 'ashore'; LAB.gear('garn', undefined, {ty:'breiflabb', mesh:360}); Math.random = LAB.NAT; const ty = S.pgear.nets.map(l => l.ty)[0];
  const pl = await LAB.plan('garn', M.id, null, false); if (pl.why || !S.ops) return {M:M.name, why:pl.why || '?'}; const o = S.ops; plan2Start(o);
  LAB.count(); const kr0 = S.cash, n0 = S.stats.trips; let tried = 0, shutTrips = 0, seaShut = 0, krShut = null, left = null; const gr = window.gearRules; window.gearRules = (...a) => { const r = gr(...a); if (r && /§ 39/.test(String(r[0]))) tried++; return r; };
  try { for (let h = 0; h < J.days * 24; h++){ const r = await LAB.play(60, 'closed', 5); if (r.left) return {M:M.name, why:'spilles ikke ferdig'}; const H = S.t / 60, d = gDate(H + 1), shut = d.getUTCMonth() === 11 && d.getUTCDate() >= 20;
      if (shut){ if (krShut == null) krShut = S.cash; if (S.boat.status !== 'port') seaShut++; } } } finally { window.gearRules = gr; }
  const A = LAB.answer(S.cur, J.days), w = o.run && o.run.wait; return {M:M.name, lat:+natLL(M.p).lat.toFixed(1), garn:ty, on:o.on, stop:o.stop && o.stop.no, forsok:tried, sjotimer:seaShut, turer:S.stats.trips - n0, kg:Math.round(A.landed || 0), kr:Math.round(S.cash - kr0), krStengt:krShut == null ? null : Math.round(S.cash - krShut), ute:mySets().length, vent:w && w.no, s:Math.round((performance.now() - w0) / 100) / 10}; }"""

async def main():
    a = argparse.ArgumentParser(); a.add_argument('--dager', type=int, default=14); a.add_argument('--sted'); a.add_argument('--dato', default='2028-12-12'); a.add_argument('--arb', type=int, default=3); A = a.parse_args(); y, m, d = map(int, A.dato.split('-')); errs, t0 = [], time.time()
    async with async_playwright() as p:
        it = iter([(k, v) for k, v in WHERE.items() if not A.sted or k in A.sted.split(',')]); out = []
        async def work():
            b, pg = await LAB.page(p, errs, boot)
            for k, (la, lo) in it:
                r = await pg.evaluate(JS, dict(la=la, lo=lo, days=A.dager, date=[y, m - 1, d, 3])); out.append((k, r)); print(k, json.dumps(r, ensure_ascii=False)[:900], flush=True)
            await b.close()
        await asyncio.gather(*[work() for _ in range(A.arb)])
    bad = [k for k, r in out if r.get('why') or not r.get('on') or r.get('forsok') or (r.get('lat', 0) >= 62 and (r.get('ute') or '21.5.' not in (r.get('vent') or '')))]
    print('OK  ' if out and not bad else 'FEIL', 'planen setter ikke breiflabbgarn i fredningstiden, trekker det som står og venter til det åpner', bad); print('sidefeil', errs[:5], f'{time.time() - t0:.0f} s')
asyncio.run(main())
