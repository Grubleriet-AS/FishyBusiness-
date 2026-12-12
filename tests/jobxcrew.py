from _env import GAME, boot
# A crew job on the gear can be called off after it has started (tilbakemelding #1110): in port the crew starts a job at once (core
# 06-services.js queueJob sets j.until), and the work queue under Vedlikehold only had ✕ for a job that had not started, so a line repair
# ordered by a slip of the finger ran to its end. Now ✕ stands also on a running crew job, and calling it off gives back what it took
# (the hooks from the store, careJobCancel) and leaves the gear as it was. The shop's paid jobs and the yard's keep ✕ only before they start.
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
        r = await pg.evaluate("""(()=>{ const R = {}, pg = S.pgear, L = pg.lines.hyse; buyGear('stamp', 'hyse', 8);
          const xs = () => { const d = document.createElement('div'); d.innerHTML = PHONE.page('verksted'); return [...d.querySelectorAll('[data-pa=jobx]')].map(e => +e.dataset.i); };
          // the crew mends the line: it starts at once, and ✕ calls it off with the line as it was
          L.cond = 0.5; const max0 = L.max; R.lr = lineFix('hyse', false); R.lrRun = S.jobs.length === 1 && S.jobs[0].until != null; R.lrX = xs();
          for (let i = 0; i < 20; i++){ S.t += 1; step(); } R.lrMid = S.jobs.length === 1 && S.jobs[0].until != null;
          PHONE.dact('verksted', 'jobx', {i:0}); R.lrAfter = {jobs:S.jobs.length, cond:L.cond, max:L.max === max0};
          // hooks changed from the store: called off while running, the hooks come back to the store
          buyGear('hooks', 100, 1); L.miss = 0.02; L.bent = 0.02; const h0 = pg.hooks; R.hk = hooksJob('hyse', false); R.hkTook = h0 - pg.hooks; R.hkRun = S.jobs.length === 1 && S.jobs[0].until != null; R.hkX = xs();
          PHONE.dact('verksted', 'jobx', {i:0}); R.hkAfter = {jobs:S.jobs.length, back:pg.hooks === h0};
          // the shop's paid repair: no ✕ once it runs, and the tap does nothing
          L.cond = 0.5; const c0 = S.cash; R.shop = lineFix('hyse', true); R.shopRun = S.jobs.length === 1 && S.jobs[0].until != null && !!S.jobs[0].shop; R.shopX = xs();
          PHONE.dact('verksted', 'jobx', {i:0}); R.shopAfter = {jobs:S.jobs.length, paid:S.cash < c0}; S.jobs = [];
          return R; })()""")
        print('jobx:', json.dumps(r, ensure_ascii=False))
        print(ok(r['lr'] is None and r['lrRun'] and r['lrMid'] and r['lrX'] == [0]), 'a running crew line repair has ✕ in the work queue', r['lrX'])
        print(ok(r['lrAfter']['jobs'] == 0 and abs(r['lrAfter']['cond'] - 0.5) < 1e-9 and r['lrAfter']['max']), 'called off while running: the job is gone and the line is as it was', r['lrAfter'])
        print(ok(r['hk'] is None and r['hkTook'] > 0 and r['hkRun'] and r['hkX'] == [0] and r['hkAfter']['jobs'] == 0 and r['hkAfter']['back']), 'hooks changed by the crew, called off while running: the hooks come back to the store', [r['hkTook'], r['hkAfter']])
        print(ok(r['shop'] is None and r['shopRun'] and r['shopX'] == [] and r['shopAfter']['jobs'] == 1 and r['shopAfter']['paid']), 'the shop\'s paid repair keeps running without ✕', [r['shopX'], r['shopAfter']])
        print('sidefeil:', errs)
        await br.close()

asyncio.run(main())
