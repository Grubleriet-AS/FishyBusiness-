"""Casting off without a hang (klynge:3d38e0da, 29.11.2026). The error list had «Heng: spillet sto stille i 5–30 s · 3d» right after a
mission's «Kjør dit» (k:turgo) and the phone closed: the echo sounder is off in port, and its first cell after the boat left the quay
(heatWork, core/12-heat.js) built the lazy tables of the fish behind density() in one task on the main thread: the landing notes for the
whole coast (fkBuild), the cod's catch for the year (trykkYear through skreiLeft) and the fishing grounds' means for the location
(feltGeo, feltLoc). Measured with the CPU slowed four times: one cell held the page 1.2-1.4 s on this machine, many times that on a slow
phone. Now they are built one at a time on the ticks while the boat lies in port (heatTick, HEATC.warm), and the sounder's slices stay
short when she sets off.
Checks, a game in the chart view (it is the same in 3D: the sounder works out its cells whatever the view), 15 s in port, then CPU 4x
and a route to Senjahopen (turSail, as «Kjør dit» does):
  1. she sets off (sailing, a plan)
  2. the longest slice of the sounder's work after she set off is under 400 ms
  3. the longest stall of a 50 ms timer after she set off is under 800 ms (the hang message starts at 5 s)
  4. no page errors
python3 tests/hengavgang.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

GO = """(async to => {
  const q = portById(to) || PORTS.filter(p => p.mottak && p.pier !== false && p.id !== S.boat.port && dist(p.p, S.boat.pos) < 35).sort((u, v) => dist(v.p, S.boat.pos) - dist(u.p, S.boat.pos))[0];
  let last = performance.now(), maxGap = 0, off = false; const iv = setInterval(() => { const n = performance.now(); if (off) maxGap = Math.max(maxGap, n - last); last = n; }, 50);
  const ok = await turSail(q.p, q.id);
  off = !!ok; last = performance.now(); HEATC.stats.maxSlice = 0;
  await new Promise(r => setTimeout(r, 12000));
  clearInterval(iv);
  return {to:q.id, ok, status:S.boat.status, plan:S.plan ? S.plan.wps.length : 0, maxSlice:Math.round(HEATC.stats.maxSlice), slices:HEATC.stats.slices, maxGap:Math.round(maxGap), warm:HEATC.warm || null};
})('senjahopen')"""


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)) if extra != '' else ''), flush=True)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={'width': 800, 'height': 1280}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME); await pg.wait_for_timeout(1500)
        await pg.evaluate("document.getElementById('modal').hidden = true; G3.show(false)")
        await pg.wait_for_timeout(15000)
        port = await pg.evaluate("({st:S.boat.status, tier:heatTier()})")
        cdp = await ctx.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        r = await pg.evaluate(GO)
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        check(port['st'] == 'port' and r['status'] == 'sailing' and r['plan'] > 0, 'båten kaster loss (fra kai, med en rute)', {'start': port, 'til': r['to'], 'status': r['status'], 'wps': r['plan']})
        check(r['slices'] > 0 and r['maxSlice'] < 400, 'ekkoloddets lengste skive etter avgang er under 400 ms', {'ms': r['maxSlice'], 'skiver': r['slices'], 'warm': r['warm']})
        check(r['maxGap'] < 800, 'siden står aldri stille i 800 ms eller mer etter avgang', {'lengste_ms': r['maxGap']})
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
