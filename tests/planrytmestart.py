# The rhythm at a later Start (tilbakemelding #1881, 29.12.2026): a plan made round the clock with four aboard, then one leaves the crew.
# The page kept «Døgndrift», its check asked for four, and Start stood on «Ikke klar ennå» for good, though the plan chooses the rhythm itself
# and day trips were open to her. Without 3D, on Senja. A: four aboard, the plan is made round the clock. B: one gone, the plan off: Start is
# open, the page says day trips and why, and looking at the page changes nothing in the plan. C: Start as the player taps it: on, day trips,
# landing every trip, the same places and legs, and she fishes. D: a fourth aboard again: Pause and Start keep the day trips, and the place or the gear changed gives
# round the clock, as the handbook says (dogndrift). E: a boat that
# still has four keeps her plan as it is, and a plan that runs is not touched.
import asyncio, json
from playwright.async_api import async_playwright
from _env import boot
from driftsplan2test import D2
ok = lambda c: 'OK  ' if c else 'FEIL'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate(D2)
        await pg.evaluate("lifeDay = () => {}; lifeInjury = () => {};")
        for rig, pick in (('juksa', "{tackle:'mark'}"), ('garn', '{}')):
            r = await pg.evaluate("""(async () => { D2.reset(1); const home = D2.boat('sjarkny', 3, true); if ('RIG' === 'garn') D2.gear('garn', 18); await mapNeed(portById(home).p, 14);
              const C = D2.spots(1, 5, 10)[0], o = S.ops = plan3New(C, 'RIG', PICK), R = {};
              const start = async () => { PLAN2UI.act('p2-start', {}); for (let i = 0; i < 600 && !S.ops.on && !S.ops.err; i++) await new Promise(q => setTimeout(q, 100)); };
              const see = () => { const h = PLAN2UI.page(); return {klar:/Start planen/.test(h), ikke:/Ikke klar/.test(h), dogn:/<span>Døgndrift/.test(h), dag:/<span>Dagdrift/.test(h), hvorfor:/Ikke døgndrift: /.test(h)}; };
              const st = () => ({on:!!o.on, err:o.err || null, rhythm:o.rhythm, when:o.land && o.land.when, made:plan2Made(o), places:JSON.stringify(o.places), M:o.M});
              await start(); R.A = st();
              const four = S.crew.slice(), run0 = o.rhythm; S.crew = four.slice(0, 2); PLAN2UI.page(); R.E1 = {on:o.on, rhythm:o.rhythm, was:run0};
              plan2Pause(o); const j0 = JSON.stringify(o); R.B = see(); R.B.same = JSON.stringify(o) === j0;
              await start(); R.C = st(); const caught0 = o.stats && o.stats.sum ? o.stats.sum.caught || 0 : 0;
              if (o.on){ await D2.run(1440, 'closed', 'C'); R.C.stop = o.stop ? o.stop.no : null; R.C.still = o.on; R.C.out = !!(S.sets.length || o.stats.sum.out || o.stats.sum.caught > caught0); }
              if (o.on) plan2Pause(o); S.crew = four; for (const c of S.crew){ c.off = false; c.fatigue = 0; } S.energy = 100; await start(); R.D0 = st(); plan2Pause(o); PLAN2UI.act(...('RIG' === 'juksa' ? ['p2-tk3', {v:'hoyt'}] : ['p2-jadd', {v:'0'}])); await start(); R.D = st();
              plan2Pause(o); const k = JSON.stringify([o.rhythm, o.land, o.made]); await start(); R.E = JSON.stringify([o.rhythm, o.land, o.made]) === k;
              return R; })()""".replace('RIG', rig).replace('PICK', pick))
            print(rig, json.dumps(r, ensure_ascii=False)[:1500])
            A, B, C, D = r['A'], r['B'], r['C'], r['D']
            print(ok(A['on'] and A['rhythm'] == 'watch' and A['when'] == 'full'), rig, 'A four aboard: made round the clock')
            print(ok(r['E1']['on'] and r['E1']['rhythm'] == 'watch'), rig, 'E one gone while the plan runs: the running plan is not touched')
            print(ok(B['klar'] and not B['ikke']), rig, 'B one gone, the plan off: Start is open')
            print(ok(B['dag'] and B['hvorfor'] and not B['dogn']), rig, 'B the page says day trips, and why not round the clock')
            print(ok(B['same']), rig, 'B looking at the page changes nothing in the plan')
            print(ok(C['on'] and C['rhythm'] == 'day' and C['when'] == 'trip' and C['made']), rig, 'C started on day trips, landing every trip')
            print(ok(C['places'] == A['places'] and C['M'] == A['M']), rig, 'C the same places and plant')
            print(ok(C.get('still') and C.get('out') and not C.get('stop')), rig, 'C she goes out and the plan runs on for a day', C.get('stop'))
            print(ok(r['D0']['on'] and r['D0']['rhythm'] == 'day' and D['on'] and D['rhythm'] == 'watch' and D['when'] == 'full'), rig, 'D four again: day trips until the gear is changed, then round the clock')
            print(ok(r['E']), rig, 'E four still: Pause and Start leave the plan as it is')
        print('sidefeil:', errs)
        await b.close()

asyncio.run(main())
