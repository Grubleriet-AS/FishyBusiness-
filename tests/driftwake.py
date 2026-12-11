"""The water a slow hull leaves, and the wake when no route sails her (Magnus 10.12.2026: «adding a wake while the boat drifts and is
fishing», and «when the boat has drifted and needs to reposition back to the fishing field, it generates no wake»). Off Bleik in a
fresh wind: lying still she drifts, and the slick behind her and the eddies by her trailing side come up (core slowWater, WK.E in
14-sea.js) without the Kelvin waves; then the engine's run back up over the ground at five knots while fishing (core lieDrift's
b.drv.up) draws the ordinary wake. A picture from above of each in tests/out/driftwake_*.png. Prints OK or FEIL per check."""
import asyncio, json, os
from playwright.async_api import async_playwright
from _env import *

def check(c, what, extra=''): print(('OK  ' if c else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))

ST = "() => { const W = G3._debug.WK, b = S.boat; return {st: b.status, E: Array.from(W.E).map(v => +v.toFixed(2)), Ed: +(W.Ed || 0).toFixed(2), on: W.u3[3], kn: +(W.kn || 0).toFixed(2), drv: b.drv ? {up: !!b.drv.up, w: !!b.drv.w} : null, lvl: G3._debug.QUAL.lvl}; }"

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await br.new_context(viewport={'width': 1000, 'height': 700})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        # (a fresh wind at the boat whatever the day's weather, so she drifts: the slick follows her leeway, not the weather's luck)
        await pg.evaluate("""async () => { const q = P(69.2765, 15.9425); await mapNeed(q, MAPD.simR); const b = S.boat; b.status = 'idle'; b.port = null; S.plan = null; S.draft = [];
          b.pos = {x:q.x, y:q.y}; b.heading = Math.PI * 0.9; b.v = 0; b.drv = null; b.driftHome = null; S.t = Math.round((Date.UTC(2027, 6, 10, 0) + 12 * 3.6e6 - EPOCH) / 6e4);
          const wa = windAt; windAt = (H, p) => Math.max(wa(H, p) || 0, 11); if (!G3.isActive()) G3.show(true); }""")
        await pg.wait_for_function("G3.isActive()", timeout=120000)
        R = {}
        # 1. drifting: the slick comes up as soon as a minute's leeway is stored (b.drv.w), and no Kelvin waves at a drift's pace
        try: await pg.wait_for_function("() => G3._debug.WK.E[0] > 0.3", timeout=300000, polling=1000)
        except Exception: print('   (the slick: not up after 5 min)')
        await pg.evaluate("() => { const c = G3._debug.cam; c.helm = false; c.dist = 70; c.pitch = 1.2; }"); await pg.wait_for_timeout(4000)
        R['drift'] = await pg.evaluate(ST)
        await pg.screenshot(path=os.path.join(OUT, 'driftwake_drift.png'))
        # 2. fishing, and the engine runs her back up over the ground at five knots (what lieDrift writes; set each frame here, since
        # the game's minute would otherwise put her to drift again before the picture)
        await pg.evaluate("""() => { const b = S.boat; b.status = 'fishing'; const h = b.heading, st = 5 * NM / 60;
          window.__up = setInterval(() => { b.drv = {x:Math.sin(h) * st, y:-Math.cos(h) * st, t:S.t, st:'fishing', up:true}; b.lieHelm = S.t; b.lieHd = null; }, 50); }""")
        try: await pg.wait_for_function("() => G3._debug.WK.u3[3] > 0.5 && G3._debug.WK.kn > 4", timeout=300000, polling=1000)
        except Exception: print('   (the run back up: no wake after 5 min)')
        await pg.evaluate("() => { const c = G3._debug.cam; c.helm = false; c.dist = 160; c.pitch = 1.15; }"); await pg.wait_for_timeout(5000)
        R['up'] = await pg.evaluate(ST)
        await pg.screenshot(path=os.path.join(OUT, 'driftwake_up.png'))
        await pg.evaluate("() => clearInterval(window.__up)")
        print(json.dumps(R))
        d, u = R['drift'], R['up']
        check(d['drv'] and d['drv']['w'] and not d['drv']['up'], 'drifting, the minute stores the leeway', d['drv'])
        check(d['E'][0] > 0.3 and d['Ed'] > 0, 'drifting: the slick and the eddies are up', [d['E'], d['Ed']])
        check(d['on'] < 0.5, 'drifting: no Kelvin waves at a drift\'s pace', d['kn'])
        check(u['on'] > 0.5 and abs(u['kn'] - 5) < 0.3, 'running back up while fishing: the ordinary wake, at five knots', u['kn'])
        check(u['E'][0] < d['E'][0], 'and the slick gives way to it', u['E'][0])
        check(not errs, 'no page errors', errs[:2])
        await br.close()
asyncio.run(main())
