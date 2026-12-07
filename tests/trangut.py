"""The way out of a harbour through narrow water, sailed by a driftsplan with the boat model (07.12.2026; a player at Flatanger: «Litt
smalt i utgangen ut ifra Flatanger mottak … Driftsplan får ikke til og kjøre ut men manuel kjøring går»).

Flatanger mottak lies in a basin whose only way out is a gap 25-30 m wide and 2-3 m deep, 60 m from the quay. Until this day every boat
sailed the gap herself, swung from side to side in it, and came out only when the last way out took her (the hands, 16b-dyn.js «stuck»,
«held», «tight»): the plastsjark stood in it for ten game minutes, the new hurtigsjark struck a mark and was given a way round, the 15 m
coastal vessel was taken by «tight» and «stuck». Now the hands take her through the narrow water on the line's first 400 m out
(dynLineHarb narrowOn, DYN.line.nw).

For each boat: a jig plan (Driftsplan 3) from the plant, the clock run to the plan's own cast off, then the game's loop as it runs when
the boat is looked at (dynTick each quarter second, the minute step on the clock). She must be 300 m from the berth within eight game
minutes of casting off, with no knock, and none of the last ways out («stuck», «held», «knock»: she stood still or struck first).
«tight» is told and not counted: the hands take a boat of 12 m or more round a sharp corner by a mark before she swings onto it, which
is meant (the 15 m boat gets one at the turn after the gap).

Two more, from the independent check of the first cut:
  - a route that ends at sea just past the gap (30 m on from the narrow water, inside the stretch the hands take her): she must come to
    its end and the route be done. The hands out from the quay did not stop for a stop that is no harbour, and she stood on the point
    for good with the route never ended (older than this for a boat of 14 m and more; the new rule gave it to every boat);
  - a place with no narrow water in the line's first 400 m (Vesterøy verft, where it lies 2.6 km on along the leg that crosses 400 m):
    DYN.line.nw is 0 and the hands' stretch out is short, as before.

Needs the whole coast in the build (tools/map/release.py, tools/map/game.py, node build.mjs). LITE. Prints OK or FEIL per check.
KYST_TRANG_TYPES=plastsjark,sjarkny,kyst15 picks the boats; KYST_TRANG_PORT another plant."""
import asyncio, json, os
from _env import boot
from driftsplan2test import D2
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'
PORT = os.environ.get('KYST_TRANG_PORT', 'mTL55')
TYPES = [t for t in os.environ.get('KYST_TRANG_TYPES', 'plastsjark,sjarkny,kyst15').split(',') if t]
RUN = r"""async ([port, vt]) => { const R = {vt};
  if (!portById(port)) return {vt, none:true};
  D2.reset(5); const home = D2.boat(vt, 3, false, port); S.equip.jukse = 2; const P = portById(home); await mapNeed(P.p, 16);
  const C = D2.spots(1, 4, 12, P.p)[0]; if (!C) return {vt, err:'no place to jig 4-12 km off'};
  const o = S.ops = plan3New(C, 'juksa', {tackle:'mark'}); o.home = home;
  const err = await new Promise(res => plan3Make(o, e => res(e || null))); if (err) return {vt, err};
  plan2Start(o); DYN.on = true; const b = S.boat, T0 = S.t, H0 = {...(DYN.handsK || {})}; let k = 0, cast = null, out = null, nw = null, lh = b.hits && b.hits.length ? b.hits[b.hits.length - 1] : null; R.hits = [];
  acc = 0; lastWall = Date.now();
  // (the plan casts off at its own hour, some two hours on; from there at most 25 game minutes are played)
  while (S.t - T0 < 400 && !(cast != null && (S.t - cast > 25 || (out != null && S.t - out > 2)))){
    if (!simAreaReady()){ await mapNeed(b.pos, 4); await new Promise(r2 => setTimeout(r2, 20)); continue; }
    dynTick(0.25); acc += 0.25 * simRate() / 60; lastWall = Date.now(); while (acc >= 1){ step(); acc -= 1; }
    if (cast == null && b.status !== 'port') cast = S.t;
    if (nw == null && DYN.line && DYN.line.dep) nw = DYN.line.nw;
    if (b.hits && b.hits.length && b.hits[b.hits.length - 1] !== lh){ const i0 = lh ? b.hits.indexOf(lh) + 1 : 0; for (const hh of b.hits.slice(i0)) R.hits.push([hh.k, hh.kn, Math.round(dist(b.pos, P.p) * 1000)]); lh = b.hits[b.hits.length - 1]; }
    if (S.plan && S.plan.replan) await new Promise(r2 => setTimeout(r2, 40)); else if (++k % 400 === 0) await new Promise(r2 => setTimeout(r2, 0));
    if (out == null && cast != null && dist(b.pos, P.p) >= 0.3) out = S.t;
    if (b.status === 'aground') break;
  }
  R.cast = cast == null ? null : Math.round(cast - T0); R.min = out == null || cast == null ? null : +(out - cast).toFixed(1); R.nw = nw; R.end = [b.status, Math.round(dist(b.pos, P.p) * 1000)];
  R.hands = {}; for (const q in (DYN.handsK || {})) if (DYN.handsK[q] - (H0[q] || 0)) R.hands[q] = DYN.handsK[q] - (H0[q] || 0);
  return R; }"""


# a route from the plant to a point at sea `past` metres on from the narrow water, sailed with the model: does it end?
SHORT = r"""async ([port, vt, past]) => { const R = {vt}, b = S.boat;
  D2.reset(6); const home = D2.boat(vt, 2, true, port), P = portById(home); await mapNeed(P.p, 16);
  const C = D2.spots(1, 4, 12, P.p)[0]; if (!C) return {vt, err:'no place 4-12 km off'};
  let r = null; try { r = await leiaRoute(P.p, C, home, null); } catch (e){ return {vt, err:'route ' + String(e).slice(0, 80)}; } if (!r || !r.wps || !r.wps.length) return {vt, err:'no route'};
  // the line as she sails it, to read where the narrow water lies along it; then the route cut `past` metres past that
  S.plan = {wps:r.wps.map(q => ({x:q.x, y:q.y, port:null, fish:0, leia:true})), idx:0, speed:BOAT.vcruise, returning:false};
  if (depart() === false) return {vt, err:'depart refused'};
  DYN.on = true; acc = 0; lastWall = Date.now(); let n = 0;
  while (n++ < 6000 && !(DYN.line && DYN.line.dep)){ if (!simAreaReady()){ await mapNeed(b.pos, 4); await new Promise(r2 => setTimeout(r2, 15)); continue; } dynTick(0.25); acc += 0.25 * simRate() / 60; lastWall = Date.now(); while (acc >= 1){ step(); acc -= 1; } }
  const T = DYN.line; if (!T) return {vt, err:'no line'}; R.nw = T.nw; R.sOut = Math.round(T.sOut);
  if (past == null){ S.plan = null; return R; }
  const s0 = T.L[T.wpAt[0] != null ? T.wpAt[0] : 0] || 0, want = (T.nw || 60) + past; let a = P.p, acc2 = 0, cut = null;   // (along the route's own legs from the harbour point)
  for (const q of r.wps){ const l = dist(a, q) * 1000; if (acc2 + l >= want){ const f = (want - acc2) / l; cut = {x:a.x + (q.x - a.x) * f, y:a.y + (q.y - a.y) * f}; break; } acc2 += l; a = q; }
  if (!cut) return {vt, err:'route shorter than the gap'};
  const keep = []; { let a2 = P.p, s2 = 0; for (const q of r.wps){ const l = dist(a2, q) * 1000; if (s2 + l >= want) break; keep.push(q); s2 += l; a2 = q; } }
  // back at the quay, and the short route sailed
  D2.boat(vt, 2, true, port); DYN.line = null; b.dyn = null;
  S.plan = {wps:keep.map(q => ({x:q.x, y:q.y, port:null, fish:0, leia:true})).concat([{x:cut.x, y:cut.y, port:null, fish:0, leia:true}]), idx:0, speed:BOAT.vcruise, returning:false}; const pl = S.plan;
  if (depart() === false) return {vt, err:'depart refused (short)'};
  const T0 = S.t; acc = 0; lastWall = Date.now(); let k = 0;
  while (S.t - T0 < 30 && S.plan === pl){
    if (!simAreaReady()){ await mapNeed(b.pos, 4); await new Promise(r2 => setTimeout(r2, 20)); continue; }
    dynTick(0.25); acc += 0.25 * simRate() / 60; lastWall = Date.now(); while (acc >= 1){ step(); acc -= 1; }
    if (++k % 400 === 0) await new Promise(r2 => setTimeout(r2, 0));
  }
  R.done = S.plan !== pl; R.min = +(S.t - T0).toFixed(1); R.end = [b.status, Math.round(dist(b.pos, cut) * 1000)]; R.len = Math.round(want); S.plan = null; return R; }"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg0 = await br.new_page(viewport={'width': 1100, 'height': 800}); await boot(pg0)
        if not await pg0.evaluate("(id) => !!portById(id)", PORT):
            print('FEIL the whole coast is not in the build (tools/map/release.py, tools/map/game.py, node build.mjs): no', PORT); await br.close(); return
        await pg0.close(); errs = []
        for vt in TYPES:
            pg = await br.new_page(viewport={'width': 1100, 'height': 800}); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            await boot(pg); await pg.evaluate(D2)
            try: r = await pg.evaluate(RUN, [PORT, vt])
            except Exception as e: r = {'vt': vt, 'err': str(e)[:300]}
            await pg.close()
            last = {k: v for k, v in (r.get('hands') or {}).items() if k in ('stuck', 'held', 'knock')}
            print(ok(not r.get('err') and r.get('min') is not None and r['min'] <= 8), '%s: 300 m out from the berth within eight game minutes of casting off' % vt, json.dumps({k: r.get(k) for k in ('err', 'cast', 'min', 'end', 'nw')}))
            print(ok(not r.get('err') and not r.get('hits') and not last), '%s: without a knock and without the last ways out (stuck, held, knock)' % vt, json.dumps({'hits': r.get('hits'), 'hands': r.get('hands')}))
            print(ok(not r.get('err') and (r.get('nw') or 0) > 0), '%s: the hands take her through the narrow water on the way out (DYN.line.nw)' % vt, r.get('nw'))
        pg = await br.new_page(viewport={'width': 1100, 'height': 800}); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await boot(pg); await pg.evaluate(D2)
        try: r = await pg.evaluate(SHORT, [PORT, 'plastsjark', 30])
        except Exception as e: r = {'err': str(e)[:300]}
        print(ok(not r.get('err') and r.get('done') and r['end'][1] <= 25), 'a route that ends at sea 30 m past the narrow water: she comes to its end and the route is done', json.dumps(r))
        try: r = await pg.evaluate(SHORT, [os.environ.get('KYST_TRANG_WIDE', 'sv518604_1497508'), 'sjark', None])
        except Exception as e: r = {'err': str(e)[:300]}
        print(ok(not r.get('err') and r.get('nw') == 0 and (r.get('sOut') or 999) < 150), 'a place with no narrow water in the first 400 m (Vesterøy verft): no stretch of this kind, and the hands\' way out is short', json.dumps(r))
        await pg.close()
        print(ok(errs == []), 'sidefeil', errs[:3])
        await br.close()


if __name__ == '__main__': asyncio.run(main())
