"""The 3D view built without a hang (klynge:38184905, 24.12.2026). The error list still had «Heng: spillet sto stille i 5–30 s · kart»,
most often with the 3D view never shown yet (g3 on:false, n:0) and a trace that ends before «3d»: [0,"start"],[2.5,"sky-henting-ferdig"],
[2.8,"catchup",30,6]. A saved game was opened, and init (view3d/18-setup.js) read Senja's 32 724 buildings and built the terrain, the
quays, the skiff and the rest in one stretch on the main thread while the chart was still the view: 4.5 s here with the CPU slowed four
times. Now it lets the page in between the parts, and between bits of the buildings.
Checks, a saved game opened again, CPU 4x, the whole scene:
  1. no long task that lies in the 3D view's build (G3.initT: t0 to t1) is 2.5 s or more (the hang message starts at 5 s). On a machine
     busy with other things every part takes longer, and there the longest is held against the whole build: at most 40 % of it (built in
     bits it is some 19 %, in one stretch all of it)
  2. the 3D view comes, with every stage of the build timed
  3. the context lost in the middle of the build is met as one lost in play: no 3D view, and the page loads again when it is given back
  4. no page errors
python3 tests/hengbygg.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

LIMIT, PART = 2500, 0.4
STAGES = ['gl', 'bygg', 'terreng', 'kai', 'båt', 'skiff', 'flagg', 'sjø', 'liv', 'havn', 'fortøying', 'mottak', 'folk', 'bunkers', 'merker']
WATCH = """window.__LT = []; new PerformanceObserver(l => { for (const e of l.getEntries()) __LT.push([Math.round(e.startTime), Math.round(e.duration)]); }).observe({entryTypes:['longtask']});"""
# the context taken away as soon as the build has begun (the shaders in, the first stage's time not yet)
LOSE = """window.__lost = 0; { const t = setInterval(() => { try { const T = G3.initT(); if (!('gl' in T) || G3.isActive()) return; clearInterval(t);
  const c = document.getElementById('gl'), g = c.getContext('webgl2') || c.getContext('webgl'), x = g.getExtension('WEBGL_lose_context');
  window.__lost = ('merker' in T) ? 2 : 1; x.loseContext(); setTimeout(() => { x.restoreContext(); }, 1500); } catch (e){} }, 1); }"""


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


async def saved(br, errs, init):
    ctx = await br.new_context(viewport={'width': 800, 'height': 1280}); pg = await ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await boot(pg, GAME); await pg.wait_for_timeout(1500)
    await pg.evaluate("save()"); await pg.add_init_script(init)
    cdp = await ctx.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    await pg.reload(); await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY", timeout=300000)
    return ctx, pg, cdp


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); errs = []
        ctx, pg, cdp = await saved(br, errs, WATCH)
        await pg.wait_for_function("G3.isActive()", timeout=300000)
        await pg.wait_for_timeout(1000)
        r = await pg.evaluate("({T:G3.initT(), lt:__LT})"); T = r['T']
        inn = [d for s, d in r['lt'] if s + d > T['t0'] and s < T['t1'] and s + d <= T['t1'] + 400]
        whole = T['t1'] - T['t0']; lim = max(LIMIT, PART * whole)
        check(inn and max(inn) < lim, 'siden står aldri stille i %.1f s eller mer mens 3D-bildet bygges bak kartet' % (lim / 1000), {'lengste_ms': max(inn or [0]), 'bygget_ms': round(whole), 'andel': round(max(inn or [0]) / whole, 2), 'lange': inn})
        check(all(k in T for k in STAGES), '3D-bildet kommer, og hver del av byggingen er tatt tida på', {k: v for k, v in T.items() if k not in ('t0', 't1')})
        await ctx.close()

        ctx, pg, cdp = await saved(br, errs, LOSE)
        # (built in one stretch there is no moment in the middle: __lost stays 0)
        try: await pg.wait_for_function("window.__lost || G3.isActive()", timeout=300000)
        except Exception: pass
        n = await pg.evaluate("window.__lost")
        try:
            await pg.wait_for_function("sessionStorage.getItem('dsb_gl_reload')", timeout=240000 if n == 1 else 20000); again = True
        except Exception: again = False
        check(n == 1 and again, 'konteksten mistet midt i byggingen: siden lastes på nytt når den kommer tilbake, som når den mistes under spill', {'midt_i': n == 1, 'lastes': again})
        await ctx.close()
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
