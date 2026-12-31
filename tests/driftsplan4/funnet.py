"""D4-1b no. 3, the whole chain with two boats and the game closed: a string of boat 1 is torn loose and drifts 3 km from its field, boat 2
lies by it with a radar and finds it, and boat 1's plan fetches it where it lies. Before, the plan hauled a found string from its field, as
if it had never moved. Three places along the coast. What it prints: the hours till it was found and till it was hauled, how far the boat
was from the gear when the haul began, the message, and the rest of boat 1's gear.
  KYST_LITE=1 KYST_DIST=<bygg> python3 tests/driftsplan4/funnet.py [--sted Mandal] [--dager 2]"""
import argparse, asyncio, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..')); sys.path.insert(0, os.path.dirname(__file__))
from playwright.async_api import async_playwright
from _env import boot
import _planlab as LAB

WHERE = {'Mandal': (58.0, 7.45), 'Rørvik': (64.9, 11.2), 'Senja': (69.5, 17.3)}
JS = """async J => { const w0 = performance.now(), L = await LAB.fleet([{t:'sjark', rig:'garn', la:J.la, lo:J.lo, same:true}, {t:'sjark', rig:'garn', la:J.la, lo:J.lo, same:true, noplan:true}], 5, Math.round((Date.UTC(2028, 5, 5, 3) - EPOCH) / 6e4)); if (L[0].why || !S.ops) return {why:L[0].why || '?'};
  S.cash = 2e5; const o = S.ops, b = S.boat, A = S.cur, M = portById(L[0].M), mine = () => S.sets.filter(s => s.vid === A && !s.lost); let k = 0;
  for (const q of o.places.filter(q => q.k === 'felt')){ await mapNeed(q, 6); b.status = 'idle'; b.port = null; b.pos = {x:q.x, y:q.y}; const sp = cycleSpec('garn', null, q.n); if (!sp) continue; sp.fid = q.id; let why = null; for (let h = 0; h < 360 && !b.gop; h += 30){ b.heading = h; why = startSet('garn', sp, 0); } if (!b.gop) return {why:'satte ikke: ' + why};
    const g = b.gop, s = Object.assign(g.s, {id:'g' + k++, vid:A, a:g.a, b:g.b, tSet:S.t - 1440, acc:{}, dead:0, lost:null, rep:false, warn:0}); s.depth = Math.round(depthF(setMid(s))); S.sets.push(s); S.gearLog = (S.gearLog || []).concat([gearLogEntry(s)]); b.gop = null; }
  b.status = 'port'; b.port = M.id; b.pos = {...M.p}; b.fishUntil = null; S.plan = null; const g0 = S.sets.find(s => s.id === 'g0'), n0 = mine().length;
  // torn loose five hours ago, 3 km off now; the other boat lies half a kilometre from it
  let d = null; for (let a = 0; a < 12 && !d; a++){ const v = {x:3 * Math.sin(a * 0.5236), y:-3 * Math.cos(a * 0.5236)}, at = z => ({x:z.x + v.x, y:z.y + v.y}), P1 = at(g0.a), P2 = at(g0.b), B = {x:P1.x + 0.3, y:P1.y + 0.4}; if (![P1, P2, B].some(z => isLand(z) || depthF(z) < 15)) d = {P1, P2, B}; } if (!d) return {why:'fant ikke åpent vann'};
  gearAdrift(g0, 5000); g0.drift.a = {...d.P1}; g0.drift.b = {...d.P2}; g0.drift.t0 = g0.lost = S.t - 300; g0.drift.km = 3;
  withVesselId(L[1].id, () => { const c = S.boat; S.equip.radar = true; c.status = 'idle'; c.port = null; c.pos = {...d.B}; c.anch = {x:d.B.x, y:d.B.y, t0:S.t}; c.fuel = BOAT.fuelCap; S.plan = null; S.ops = null; });
  LAB.count(); let found = null, haul = null; const F = window.gearFound, H = window.startHaul, C = window.gearCycle, t1 = S.t; let was = null;   // (was: where the boat is as the stop begins; the haul itself lays her at the string's end)
  window.gearCycle = function(){ was = {...S.boat.pos}; return C.apply(this, arguments); }; window.gearFound = function(s){ if (s.id === 'g0') found = {h:(S.t - t1) / 60, av:S.cur}; return F.apply(this, arguments); };
  window.startHaul = function(id){ const s = S.sets.find(x => x.id === id); if (id === 'g0' && !haul) haul = {h:Math.round((S.t - t1) / 6) / 10, av:S.cur, km:Math.round(100 * Math.min(kmTrue(was, s.a), kmTrue(was, s.b))) / 100}; return H.apply(this, arguments); };
  try { for (let h = 0; h < J.days * 6; h++){ const r = await LAB.play(240, 'closed', 5); if (r.left) return {why:'spilles ikke ferdig'}; } } finally { window.gearFound = F; window.startHaul = H; window.gearCycle = C; }
  const said = (S.msgs || S.log || []).map(m => m.no || m.b || m.t || '').concat((S.log || []).map(m => m.no || m.t || '')).filter(x => /Radaren har funnet/.test(x))[0] || null;
  return {M:M.name, n:n0, found:found && {h:Math.round(found.h * 10) / 10, avBåt2:found.av === L[1].id}, haul:haul && {h:haul.h, avBåt1:haul.av === A, km:haul.km}, igjen:S.sets.some(s => s.id === 'g0'), bok:LAB.books(), melding:said, s:Math.round((performance.now() - w0) / 1000)}; }"""

async def main():
    a = argparse.ArgumentParser(); a.add_argument('--sted'); a.add_argument('--dager', type=int, default=2); a.add_argument('--arb', type=int, default=2); A = a.parse_args(); errs = []; t0 = time.time(); out = []
    async with async_playwright() as p:
        it = iter([(k, v) for k, v in WHERE.items() if not A.sted or k in A.sted.split(',')])
        async def work():
            b, pg = await LAB.page(p, errs, boot)
            for k, (la, lo) in it: r = await pg.evaluate(JS, dict(la=la, lo=lo, days=A.dager)); out.append((k, r)); print(k, json.dumps(r, ensure_ascii=False)[:1200], flush=True)
            await b.close()
        await asyncio.gather(*[work() for _ in range(A.arb)])
    bad = [k for k, r in out if not (r.get('found') or {}).get('avBåt2') or not (r.get('haul') or {}).get('avBåt1') or r['haul']['km'] > 0.6 or r['igjen'] or r['bok']['cashErr']]
    print('OK  ' if out and not bad else 'FEIL', 'på drift, funnet av den andre båtens radar, hentet av planen der det ligger, med spillet lukket', bad); print('sidefeil', errs[:5], f'{time.time() - t0:.0f} s')
asyncio.run(main())
