"""The water a slow hull leaves, and the wake when no route sails her (Magnus 10.12.2026: «adding a wake while the boat drifts and is
fishing», and «when the boat has drifted and needs to reposition back to the fishing field, it generates no wake»). Off Bleik in a
fresh wind: lying still she drifts, and the slick behind her and the eddies by her trailing side come up (core slowWater, WK.E in
14-sea.js) without the Kelvin waves; then the engine's run back up over the ground at five knots while fishing (core lieDrift's
b.drv.up) draws the ordinary wake. And where she lies, the white line where the sea meets her sides and the rings she sends out
(Magnus 13.12.2026, restStep, WK.F), which give way under way. A picture from above of each in tests/out/driftwake_*.png. Prints OK or FEIL per check."""
import asyncio, json, os
from playwright.async_api import async_playwright
from _env import *

def check(c, what, extra=''): print(('OK  ' if c else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))

ST = "() => { const W = G3._debug.WK, b = S.boat; return {st: b.status, E: Array.from(W.E).map(v => +v.toFixed(2)), Ed: +(W.Ed || 0).toFixed(2), F: W.F ? Array.from(W.F).map(v => +v.toFixed(3)) : [0, 0, 0, 0], G: W.G ? Array.from(W.G).map(v => +v.toFixed(2)) : null, err: W.wl ? +W.wl.err.toFixed(3) : null, hb: VESSELS[b.type].beam / 2, on: W.u3[3], kn: +(W.kn || 0).toFixed(2), drv: b.drv ? {up: !!b.drv.up, w: !!b.drv.w} : null, lvl: G3._debug.QUAL.lvl}; }"

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await br.new_context(viewport={'width': 1000, 'height': 700})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        # (a fresh wind at the boat whatever the day's weather, so she drifts: the slick follows her leeway, not the weather's luck)
        # (and no «engine failure in rough seas» (risk in core/05-vessels.js): that wind lets its dice come up, and with the engine down she
        # does not drift, so the check stood on the dice; R['engine'] lists the minutes it was put back)
        # (and in the most open water within 8 km of Bleik: within 60 m of land (LIE.land) she is held off it and stops drifting, and
        # in some of the day's winds the old spot was that near after a minute: red 13.12.2026 with 'idle', no leeway, the probe showing
        # one minute's drift and then none)
        await pg.evaluate("""async () => { const c0 = P(69.2765, 15.9425); await mapNeed(c0, MAPD.simR); const b = S.boat;
          let q = c0, best = -1; for (let dx = -8; dx <= 8; dx += 1) for (let dy = -8; dy <= 8; dy += 1){ const p = {x:c0.x + dx, y:c0.y + dy}; let d = -1; try { d = isLand(p) ? -1 : Math.min(coastDist(p), 4); } catch (e){} if (d > best){ best = d; q = p; } }
          window.__open = +best.toFixed(2); b.status = 'idle'; b.port = null; S.plan = null; S.draft = [];
          b.pos = {x:q.x, y:q.y}; b.heading = Math.PI * 0.9; b.v = 0; b.drv = null; b.driftHome = null; S.t = Math.round((Date.UTC(2027, 6, 10, 0) + 12 * 3.6e6 - EPOCH) / 6e4);
          const wa = windAt; windAt = (H, p) => Math.max(wa(H, p) || 0, 11); if (!G3.isActive()) G3.show(true);
          window.__eng = []; setInterval(() => { if (b.status === 'engine'){ window.__eng.push(S.t); b.status = b.prev || 'idle'; b.prev = null; b.engineUntil = 0; } }, 200); }""")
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
        R['engine'] = await pg.evaluate('window.__eng'); R['open_km'] = await pg.evaluate('window.__open')
        print(json.dumps(R))
        d, u = R['drift'], R['up']
        check(d['drv'] and d['drv']['w'] and not d['drv']['up'], 'drifting, the minute stores the leeway', [d['st'], d['drv']])
        check(d['E'][0] > 0.3 and d['Ed'] > 0, 'drifting: the slick and the eddies are up', [d['E'], d['Ed']])
        check(d['on'] < 0.5, 'drifting: no Kelvin waves at a drift\'s pace', d['kn'])
        check(u['on'] > 0.5 and abs(u['kn'] - 5) < 0.3, 'running back up while fishing: the ordinary wake, at five knots', u['kn'])
        check(u['E'][0] < d['E'][0], 'and the slick gives way to it', u['E'][0])
        # 3. the water by her hull where she lies (restStep, 13.12.2026): the white line along her sides and the rings, both gone under way
        check(d['F'][3] > 0.25 and d['F'][2] > 0.02, 'lying still: the waterline\'s white line and the rings are up', d['F'])
        check(u['F'][3] < 0.05 and u['F'][2] < 0.01, 'at five knots they give way to the hull\'s own foam', u['F'])
        # (Magnus 13.12.2026, tmp/liggertilkai.png: the line stood out past the trebåt's stems and off her sides, drawn from the gunwale's
        # length and beam, and then off her lean ends, drawn with one curve for all; now her waterline is measured on the near model and
        # each end fitted, wlOf; a flared hull is narrower there than at the gunwale)
        check(d['G'] and d['G'][2] < 0.9 * d['hb'], 'the line follows her waterline from the model, not the gunwale\'s beam', [d['G'], d['hb']])
        check(d['err'] is not None and d['err'] < 0.08, 'and its shape, fitted per end, misses the model\'s waterline by under 8 cm', d['err'])
        # (the independent review 13.12.2026: the skiff, widest at her transom, fell back to the gunwale, and the big hulls missed by up to
        # half a metre; every boat in the shop gets her own line, the small ones within 10 cm, the levels she floats between, -0.1 to 0.05 m)
        A = await pg.evaluate("() => Object.keys(VESSELS).map(t => { const f = G3._debug.wlOf(t); return [t, [6, 7, 8, 9].map(k => { const w = f && f(k); return w ? [+w.hb.toFixed(2), +w.err.toFixed(3)] : null; })]; })")
        print('INFO waterline per boat [half beam, worst miss outside] at -0.1, -0.05, 0, 0.05 m:', A)
        check(all(all(l) for _, l in A), 'every boat has her waterline from her model, at every level she floats at', [t for t, l in A if not all(l)])
        check(all(e < 0.1 for _, l in A for hb, e in filter(None, l) if hb < 2), 'the small boats\' lines miss by under 10 cm', [t for t, l in A if any(x and x[0] < 2 and x[1] >= 0.1 for x in l)])
        check(not errs, 'no page errors', errs[:2])
        await br.close()
asyncio.run(main())
