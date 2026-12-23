"""Leppe3d (23.12.2026): the wrasse pots in 3D (tools/gear/lepteine.py, view3d/10-gear.js lepWork and drawLepStacks, vessel3d.js potSpots,
09-landing-deck.js drawLiveWell). Before, the 3D drew the crab pot for them, nothing at all on the open boats, never those aboard, and the
wrasse as king crabs on the gutting table. Checked on the skiff and a sjark, the time in the work held (G3._debug.pota.fix): the pots aboard
stand in their stacks, all of them; hauling adds those that have come up; the wrasse swim in the tub of sea water; on the skiff the fisher's
hands are on the pot while it lies on the rail. No picture is looked at: tests/potshot.py is the pattern for one.
"""
import asyncio
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright
ok = lambda c: 'OK  ' if c else 'FEIL'
SET = r"""([op, type, n, done]) => { const b = S.boat; S.tut = 0; S.cash = 1e6; S.t = Math.round((Date.UTC(2027, 6, 20, 10) - EPOCH) / 6e4); b.type = type; applyVessel(); G3.vesselChanged(); S.settings.autoOn = false; if (typeof DYN !== 'undefined') DYN.on = false;
  S.pgear = newPGear(); for (const k of Object.keys(EQUIP)) if (EQUIP[k].fit && EQUIP[k].fit.rig) S.equip[k] = false;
  const p = {...GROUNDS[0].p}, e = {x:p.x + n * POTS.lep.km, y:p.y}; b.rig = 'juksa'; S.pgear.pots.lep = op ? 0 : n; S.mult = 0; S.plan = null;
  S.sets = op ? [{id:'pz', vid:S.cur, kind:'teine', pot:'lep', n, bait:'krabbe', a:p, b:e, tSet:S.t - 1440, acc:{leppefisk:{kg:6, n:60, ts:0}}, dead:0, lost:null, rep:false, warn:0, heavy:false, depth:5}] : [];
  S.hold = [{sp:'leppefisk', cls:1, kg:12, n:110, bled:false, iced:false, hr:0, fresh:100, gut:false, hook:false}];
  b.status = op ? 'fishing' : 'idle'; b.port = null; b.pos = {...p}; b.heading = 0.4; b.v = 0; b.fishUntil = S.t + 600;
  b.gop = op ? {op:'haul', kind:'teine', sid:'pz', n, done, prog:0, a:p, b:e, kg:0, rel:0, dead:0, hooksPer:0, lep:true} : null; G3._debug.pota.fix = op ? 0.6 : null; }"""
GET = "() => { const K = G3._debug.kitStat, g = S.boat.gop; return {lep:K.lep, well:K.well, pots:K.pots, done:g ? g.done : null, grip:K.lepGrip, gl:G3._debug.glErr()}; }"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 640, 'height': 400}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await boot(pg, GAME3D_MIN); await pg.wait_for_function("G3.isActive()", timeout=180000)
        async def at(*a):
            await pg.evaluate(SET, list(a)); await pg.wait_for_timeout(5000); return await pg.evaluate(GET)
        for t, n in (('skiff', 12), ('sjark', 45)):
            r = await at(None, t, n, 0); print(ok(r['lep'] == n and r['pots'] == 0 and r['well'] == 8), f'{t}: all {n} wrasse pots stand in their stacks, no crab pot, and the wrasse swim in the tub', r)
            r = await at('haul', t, 12, 7); print(ok(r['done'] is not None and r['lep'] == r['done'] >= 7 and r['well'] >= 8), f'{t}: hauling, the pots that have come up are in the stacks', r)
            if t == 'skiff': print(ok(r['grip'] is not None and r['grip'] < 0.1), 'skiff: his hands are on the pot on the rail (m from its upper edge)', r['grip'])
        print(ok(errs == []), 'page errors', errs[:3]); await b.close()
asyncio.run(main())
