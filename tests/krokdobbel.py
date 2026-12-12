from _env import GAME, boot
# Changing the hooks on a line could be ordered again and again (tilbakemelding #1115): the hooks to change (core/10b-gearcare.js
# hooksNeed) only drop when the job is done, so while a crew job stood in the work queue the button was still there, and each tap
# queued one more job that took the same number of hooks from the store. Now the hooks already in a queued job count as being changed:
# a second order is refused, nothing more leaves the store, and the button is gone until there is something left to change.
import asyncio, json
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'
PREP = """(()=>{ S.equip.linehaler = true; S.tut = 0; S.cash = 1e7; S.settings.autoOn = false; S.settings.careAuto = false; S.stock = initStock();
  const b = S.boat; b.type = 'sjark'; applyVessel(); b.status = 'port'; b.port = 'finnsnes'; b.pos = {...portById('finnsnes').p}; b.gear = true;
  S.pgear = newPGear(); S.jobs = []; S.sets = []; S.crew = []; for (let i = 0; i < 2; i++) S.crew.push(Object.assign(genCrew(), {bi:false, off:false}));
})()"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg = await (await br.new_context(viewport={'width':1100, 'height':800})).new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg); await pg.evaluate(PREP)
        r = await pg.evaluate("""(()=>{ const R = {}, pg = S.pgear, L = pg.lines.hyse; buyGear('stamp', 'hyse', 8); buyGear('hooks', 1000, 2);
          L.miss = 0.02; L.bent = 0.02; R.need0 = hooksNeed('hyse'); const h0 = pg.hooks;
          R.first = hooksJob('hyse', false); R.took1 = h0 - pg.hooks; R.needQ = hooksNeed('hyse');
          const h1 = pg.hooks; R.second = hooksJob('hyse', false); R.took2 = h1 - pg.hooks; R.hk = S.jobs.filter(j => j.kind === 'hk').length;
          R.shop = careQuote('hooks', 'hyse', true);
          // the job done: the line's hooks are in order, and nothing is left to change
          for (let i = 0; i < 2000 && S.jobs.length; i++){ S.t += 1; step(); } R.left = S.jobs.length; R.needEnd = hooksNeed('hyse');
          // half the hooks in store: the rest can be changed when more are bought, and only the rest
          S.jobs = []; L.miss = 0.05; L.bent = 0.05; const need = hooksNeed('hyse'); pg.hooks = Math.floor(need / 2); R.part = hooksJob('hyse', false);
          R.partN = S.jobs.length ? S.jobs[0].n : 0; pg.hooks = 10000; R.rest = hooksJob('hyse', false); R.restN = S.jobs.length > 1 ? S.jobs[1].n : 0; R.partNeed = need;
          R.third = hooksJob('hyse', false); R.hk2 = S.jobs.filter(j => j.kind === 'hk').length; S.jobs = [];
          return R; })()""")
        print('krok:', json.dumps(r, ensure_ascii=False))
        print(ok(r['first'] is None and r['took1'] == r['need0'] and r['need0'] > 0 and r['needQ'] == 0), 'the first order takes the hooks it needs, and nothing is left to change while it runs', [r['need0'], r['took1'], r['needQ']])
        print(ok(r['second'] is not None and r['took2'] == 0 and r['hk'] == 1), 'a second order is refused and takes no hooks from the store', [r['second'], r['took2'], r['hk']])
        print(ok(r['shop'] is None), 'the shop has no hooks to change on that line either while the crew does it', r['shop'])
        print(ok(r['left'] == 0 and r['needEnd'] == 0), 'when the job is done the hooks are in order', [r['left'], r['needEnd']])
        print(ok(r['part'] is None and r['rest'] is None and r['partN'] + r['restN'] == r['partNeed'] and r['third'] is not None and r['hk2'] == 2), 'a part order with too few hooks leaves only the rest to order', [r['partN'], r['restN'], r['partNeed'], r['hk2']])
        print('sidefeil:', errs)
        await br.close()

asyncio.run(main())
