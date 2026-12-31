"""D4-1b no. 2: an open boat with you aboard lying at a quay with no bed, worn out, as the weather leaves her (a save that already stands so).
Six places along the coast; the plan goes on by itself for two game days, the game closed. What it prints for each: where she lay, where
she went to sleep, the hours till she left for it, your energy, the trips after it, and whether she stood still for good.
  KYST_LITE=1 KYST_DIST=<bygg> python3 tests/driftsplan4/planseng.py [--baat trebat] [--dager 2]"""
import argparse, asyncio, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..')); sys.path.insert(0, os.path.dirname(__file__))
from playwright.async_api import async_playwright
from _env import boot
import _planlab as LAB

WHERE = {'Mandal': (58.0, 7.45), 'Egersund': (58.4, 5.95), 'Frøya': (63.7, 8.7), 'Rørvik': (64.9, 11.2), 'Senja': (69.5, 17.3), 'Honningsvåg': (71.0, 25.9)}
JS = """async J => { const w0 = performance.now(); LAB.fresh(5, Math.round((Date.UTC(2028, 5, 5, 3) - EPOCH) / 6e4));
  const M = LAB.plantAt(J.la, J.lo, J.t); LAB.seedRnd(5); S.home = J.naust ? M.id : M.p.y > 900 ? 'husoy' : LAB.plantAt(58, 7.45, J.t).id; LAB.boat(J.t, M.id, true, false, 1); LAB.gear('garn'); Math.random = LAB.NAT; S.energy = 100; S.cash = J.kr;
  const pl = await LAB.plan('garn', M.id, null, false); if (pl.why || !S.ops) return {M:M.name, why:pl.why || '?'};
  const Q = PORTS.filter(q => !q.rorbu && q.id !== M.id && q.id !== S.ops.home && kmTrue(q.p, M.p) > 4 && !portWhy(q, J.t)).sort((a, b) => kmTrue(a.p, M.p) - kmTrue(b.p, M.p))[0];
  plan2Start(S.ops); const b = S.boat, o = S.ops; b.port = Q.id; b.pos = {x:Q.p.x, y:Q.p.y}; b.status = 'port'; S.plan = null; S.energy = 6; S.rest = null; o.run = {day:null, i:0, trip:null, wait:null, replan:true}; o.hold = 0;
  LAB.count(); const seen = [], t0 = S.t, D0 = (S.dockLog || []).length, n0 = S.stats.trips; let e1 = null, rest = null, left = null, back = null;
  for (let h = 0; h < J.days * 48; h++){ const r = await LAB.play(30, 'closed', 5); if (r.left) return {M:M.name, Q:Q.name, why:'spilles ikke ferdig'};
    const w = o.run && o.run.wait; if (w && (!seen.length || seen[seen.length - 1][1] !== w.no.replace(/[0-9]+:[0-9]+/g, ''))) seen.push([(S.t - t0) / 60, w.no.replace(/[0-9]+:[0-9]+/g, '')]);
    if (left == null && b.port !== Q.id) left = (S.t - t0) / 60; if (rest == null && S.restBack && !back) back = {h:(S.t - t0) / 60, jobs:(jobsLive() || []).map(j => j.kind || j.k).join(',')}; if (rest == null && S.rest) rest = {port:portById(S.rest.port || b.port).name, w:S.rest.w, h:(S.t - t0) / 60, km:Math.round(kmTrue(portById(b.port).p, Q.p) * 10) / 10}; }
  const A = LAB.answer(S.cur, J.days); return {M:M.name, Q:Q.name, home:(portById(o.home) || {}).name, left, rest, energy:Math.round(S.energy), ut:S.stats.trips - n0, trips:A.trips, back, st:b.status, seen:seen.slice(0, 6), s:Math.round((performance.now() - w0) / 100) / 10, books:LAB.books()}; }"""

async def main():
    a = argparse.ArgumentParser(); a.add_argument('--baat', default='trebat'); a.add_argument('--dager', type=int, default=2); a.add_argument('--sted'); a.add_argument('--penger', type=int, default=50000); a.add_argument('--naust', action='store_true', help='your own naust by the plant she fishes from (else far off: the nearest bed is a rorbu)'); a.add_argument('--arb', type=int, default=2); A = a.parse_args(); errs = []; t0 = time.time()
    async with async_playwright() as p:
        it = iter([(k, v) for k, v in WHERE.items() if not A.sted or k in A.sted.split(',')]); out = []
        async def work():
            b, pg = await LAB.page(p, errs, boot)
            for k, (la, lo) in it:
                r = await pg.evaluate(JS, dict(la=la, lo=lo, t=A.baat, days=A.dager, naust=A.naust, kr=A.penger)); out.append((k, r)); print(k, json.dumps(r, ensure_ascii=False)[:900], flush=True)
            await b.close()
        await asyncio.gather(*[work() for _ in range(A.arb)])
    bad = [k for k, r in out if not r.get('rest') or r.get('ut', 0) < 2]
    print('OK  ' if out and not bad else 'FEIL', 'hun går til en seng, du hviler der, og planen går videre på alle stedene', bad); print('sidefeil', errs[:5], f'{time.time() - t0:.0f} s')
asyncio.run(main())
