"""No money and an empty tank (Jonas 31.12.2026: fuel on credit when both are empty): a boat with you aboard, rested, at the plant's quay
with --penger on the account and --tank litres left, and the plan on. Six places along the coast, played closed for --dager game days. What it
prints for each: the trips and the kilos landed, the account at its lowest and at the end, the minutes adrift with a dry tank, the tows, the
fuel bought, and what the plan and the log said about it.
  KYST_LITE=1 KYST_DIST=<bygg> python3 tests/driftsplan4/plantank.py [--baat trebat] [--rig garn] [--tank 1] [--penger 0] [--uten-pumpe]
--uten-pumpe: no pump at the plant she lies at, so she must go to the nearest one first."""
import argparse, asyncio, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..')); sys.path.insert(0, os.path.dirname(__file__))
from playwright.async_api import async_playwright
from _env import boot
import _planlab as LAB

WHERE = {'Mandal': (58.0, 7.45), 'Egersund': (58.4, 5.95), 'Frøya': (63.7, 8.7), 'Rørvik': (64.9, 11.2), 'Senja': (69.5, 17.3), 'Honningsvåg': (71.0, 25.9)}
JS = """async J => { const w0 = performance.now(); LAB.fresh(5, Math.round((Date.UTC(2028, 5, 5, 3) - EPOCH) / 6e4));
  const M = LAB.plantAt(J.la, J.lo, J.t); LAB.seedRnd(5); S.home = M.id; LAB.boat(J.t, M.id, true, false, J.folk); LAB.gear(J.rig); Math.random = LAB.NAT; S.energy = 100; S.cash = J.kr;
  const pl = await LAB.plan(J.rig, M.id, null, false); if (pl.why || !S.ops) return {M:M.name, why:pl.why || '?'};
  if (J.torr) M.fuel = false;
  plan2Start(S.ops); const b = S.boat, o = S.ops; b.fuel = J.tank; S.bank && (S.bank.spare = 0);
  LAB.count(); const said = [], t0 = S.t, n0 = S.stats.trips; let low = S.cash, tow = 0, out = null; const n = {}, L0 = new Set((S.log || []).map(x => x.t + (x.no || '')));
  for (let h = 0; h < J.days * 24; h++){ const r = await LAB.play(60, 'closed', 5); if (r.left) return {M:M.name, why:'spilles ikke ferdig', st:b.status}; low = Math.min(low, S.cash); if (b.status === 'tow') tow++; if (out == null && b.status !== 'port') out = (S.t - t0) / 60;
    const w = o.run && o.run.wait, x = o.stop ? 'STOPP ' + o.stop.no : w ? w.no : null, y = x && x.replace(/[0-9]+:[0-9]+/g, ''); if (y && !n[y]){ n[y] = 1; said.push([Math.round((S.t - t0) / 60), y.slice(0, 150)]); } }
  const A = LAB.answer(S.cur, J.days), lg = (S.log || []).filter(x => !L0.has(x.t + (x.no || '')) && /drivstoff|Fyller|Fylte|diesel|bensin|kreditt|slept|Slept/.test(x.no || '')).map(x => x.no.slice(0, 110));
  return {M:M.name, ut:S.stats.trips - n0, out, trips:A.trips, kg:Math.round(A.landed || 0), low:Math.round(low), kr:Math.round(S.cash), adrift:A.adrift, tow, tank:Math.round(b.fuel), st:b.status, on:o.on, said:said.slice(0, 6), lg:lg.slice(0, 8), s:Math.round((performance.now() - w0) / 1000)}; }"""

async def main():
    a = argparse.ArgumentParser(); a.add_argument('--baat', default='trebat'); a.add_argument('--rig', default='garn'); a.add_argument('--dager', type=int, default=2); a.add_argument('--sted'); a.add_argument('--penger', type=int, default=0); a.add_argument('--tank', type=float, default=1); a.add_argument('--folk', type=int, default=1); a.add_argument('--uten-pumpe', action='store_true'); a.add_argument('--arb', type=int, default=3); A = a.parse_args(); errs = []; t0 = time.time()
    async with async_playwright() as p:
        it = iter([(k, v) for k, v in WHERE.items() if not A.sted or k in A.sted.split(',')]); out = []
        async def work():
            b, pg = await LAB.page(p, errs, boot)
            for k, (la, lo) in it:
                r = await pg.evaluate(JS, dict(la=la, lo=lo, t=A.baat, rig=A.rig, days=A.dager, kr=A.penger, tank=A.tank, folk=A.folk, torr=A.uten_pumpe)); out.append((k, r)); print(k, json.dumps(r, ensure_ascii=False)[:1500], flush=True)
            await b.close()
        await asyncio.gather(*[work() for _ in range(A.arb)])
    bad = [k for k, r in out if not r.get('kg') or r.get('adrift') or r.get('tow') or r['kr'] < 0]
    print('OK  ' if out and not bad else 'FEIL', 'hun kommer ut og leverer uten å gå tom, og leveringen dekker drivstoffet, på alle stedene', bad); print('sidefeil', errs[:5], f'{time.time() - t0:.0f} s')
asyncio.run(main())
