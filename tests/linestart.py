# A line plan started with the tubs unbaited and no bait aboard (tilbakemelding #1419: a sjark in the north, the plan on line did
# nothing after Start and never set the line). Without 3D (LITE), on Senja, with driftsplan2test's harness (a fixed date, a seeded
# Math.random, the loop held). The plan goes to the plant for bait and home, where the tubs are baited as a crew job (10-gear.js egnSelf:
# off the line aboard while it runs). Before the fix:
#  - a day laid while the job ran found the line unbaited and waited idle until the next morning («Ikke noe å gjøre i dag: lina er ikke
#    egnet»), though plan2Go waits for the crew's jobs before she leaves; with you alone aboard (you rest first, then bait) that was
#    every first day;
#  - the bait for the tubs set and hauled the same day was not bought at the landing, so the baiting that evening failed («Lina ble
#    ikke egnet») and the next day went for bait again: the line was set every other day at best.
# Played open (the loop let go every ten minutes) and closed (as catchUp plays it), you alone aboard and with one hand besides.
import asyncio, json
from playwright.async_api import async_playwright
from _env import boot
from driftsplan2test import D2
ok = lambda c: 'OK  ' if c else 'FEIL'

RUN = r"""(async ([n, mode]) => { D2.reset(1); const home = D2.boat('sjark', n, true); D2.gear('line', 4);
  const L0 = S.pgear.lines.hyse; L0.baited = 0; L0.bt = {}; S.pgear.bait = {};
  await mapNeed(portById(home).p, 14);
  const C = D2.spots(1, 5, 10)[0], err = await mk3(C, 'line', {lk:'hyse', bait:'sild'}), o = S.ops; if (err) return {err};
  plan2Start(o); const L = await D2.run(3 * 1440, mode, 'L');
  const day = t => +t.slice(1, t.indexOf(' '));
  return {sets:L.gearLog.map(g => g.set), setDays:L.gearLog.map(g => day(g.set)), idle:L.msgs.filter(m => /lina er ikke egnet/.test(m[1])), notBaited:L.log.filter(m => /Lina ble ikke egnet/.test(m[1])),
    ops:{on:L.ops.on, stop:L.ops.stop}, ev:L.ev.slice(0, 60).map(e => e[0] + ' ' + e[1])}; })"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate(D2)
        await pg.evaluate("lifeDay = () => {}; lifeInjury = () => {};")
        await pg.evaluate("() => { window.mk3 = (c, rig, pick) => { const o = S.ops = plan3New(c, rig, pick); return new Promise(res => plan3Make(o, err => res(err || null))); }; }")
        for n, mode in [(0, 'open'), (0, 'closed'), (1, 'closed')]:
            tag = ('alene' if n == 0 else 'med en til') + ', ' + ('åpent' if mode == 'open' else 'lukket')
            r = await pg.evaluate(RUN, [n, mode])
            if r.get('err'): print('FEIL', tag, 'the plan is made', r['err']); continue
            print(tag, json.dumps({k: r[k] for k in ['sets', 'idle', 'notBaited', 'ops']}, ensure_ascii=False)[:700])
            print(ok(r['setDays'][:1] == [1]), tag + ': the line is set the day the plan is started (bait bought, the tubs baited, then out)', r['sets'][:3])
            print(ok(not r['idle']), tag + ': the plan never says there is nothing to do because the line is not baited while the tubs are being baited', r['idle'][:2])
            print(ok(not r['notBaited']), tag + ': the bait for the tubs hauled is bought at the landing, so the baiting at home never fails for want of it', r['notBaited'][:2])
            # (alone, the first day's set goes late, after the bait and your rest and baiting, and its haul in the night is rested off
            # the next day by the day's own rules: two days of three; with one hand besides, all three)
            need = [1, 2, 3] if n else [1, 3]
            print(ok(sorted(set(r['setDays'])) == need and r['ops']['on'] and not r['ops']['stop']), tag + ': the line is set on the days ' + str(need) + ' of three, never a day lost to fetch bait, and the plan is still on', [r['setDays'], r['ops']])
            if sorted(set(r['setDays'])) != need or r['idle']: print('  ', r['ev'])
        print(ok(not errs), 'no page errors', errs[:3])
        await b.close()
asyncio.run(main())
