#!/usr/bin/env python3
"""The same moment drawn by SwiftShader and by Mesa, pixel against pixel (#405, 28.12.2026).

  python3 tools/ci/tegnelik.py bilder swiftshader ut/ss1      the scenes with one renderer (a build in dist/ first)
  python3 tools/ci/tegnelik.py lik ut/ss1 ut/ss2 ut/mesa1     the first against each of the others, and a sheet beside the first

A test's own pictures cannot answer this: they are taken when the clock says so, and the slow renderer's boat has then sailed elsewhere
(wakeshot) or the picture has a dialog over it (sunshot). Here the page's clock is ours. It runs while the page
and the scene are loaded, is then set to one and the same time in every run, and goes 50 ms a frame from there. The seed is the tests'. What
is left between two runs with the SAME renderer is what comes from elsewhere (the workers' answers), so run it twice and read that first.
"""
import asyncio, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KLOKKE = """(() => { const r0 = performance.now(), d0 = 1829995200000, real = performance.now.bind(performance), K = window.__K = {mode:'går', v:1000, base:r0 - 1000, step:0, f:0, t:0};
  const now = () => K.mode === 'går' ? real() - K.base : K.v;
  performance.now = now; Date.now = () => Math.round(d0 + now());
  K.gaa = () => { K.base = real() - K.v; K.mode = 'går'; }; K.sett = v => { K.v = v; K.mode = 'stille'; };
  const raf0 = window.requestAnimationFrame.bind(window); window.requestAnimationFrame = f => raf0(() => f(now()));
  raf0(function L(){ K.f++; if (K.step > 0){ K.step--; K.v += 50; } raf0(L); }); })()"""
SET = "S.t = Math.round((Date.UTC(2027, 5, 10, %d) - EPOCH) / 6e4); WX_FORCE = {w:%s, d:315}; S.mult = 0.00001; { const b = S.boat, q = %s; b.status = 'idle'; b.port = null; S.plan = null; b.pos = {x:q.x, y:q.y}; b.v = 0; b.heading = 2.2; } G3._debug.bv.init = false; G3._debug.WV.init = false; { const c = G3._debug.cam; c.helm = false; c.dist = %s; c.pitch = %s; c.yaw = %s; }"
SCENER = [('sjo-frisk', 11, 8, 'GROUNDS[0].p', 40, 0.3, 2.6), ('sjo-storm', 11, 25, 'GROUNDS[0].p', 60, 0.25, 2.6), ('havn-dag', 11, 4, 'PORTS[0].p', 120, 0.35, 0.8),
          ('havn-kveld', 21, 4, 'PORTS[0].p', 90, 0.2, 2.4), ('land-ovenfra', 11, 4, 'PORTS[0].p', 700, 0.7, 0.8), ('baaten', 11, 4, 'PORTS[0].p', 12, 0.25, 1.4)]


async def bilder(gl, ut):
    os.environ['KYST_GL'] = gl; ut = os.path.abspath(ut); os.makedirs(ut, exist_ok=True)
    sys.path.insert(0, os.path.join(ROOT, 'tests'))
    from _env import GAME, boot
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 800, 'height': 500}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(KLOKKE); await boot(pg, GAME + ',life0'); print('startet', flush=True)
        await pg.wait_for_function('G3.isActive()', timeout=600000)
        await pg.add_style_tag(content='body *{visibility:hidden !important} #gl{visibility:visible !important}')
        for i, (navn, h, w, sted, dist, pitch, yaw) in enumerate(SCENER):
            await pg.evaluate('__K.gaa()'); await pg.evaluate(SET % (h, w, sted, dist, pitch, yaw)); f0 = await pg.evaluate('__K.f')
            await pg.wait_for_function('f => __K.f > f && G3._debug.SSL.n.on && !G3._debug.SSL.n.job && !G3._debug.SSL.w.job && !G3._debug.tjobs.g', arg=f0 + 12, timeout=900000)
            # the one moment, the scene set anew at it, and twelve frames of 50 ms, the last of them left standing
            await pg.evaluate('t => { __K.sett(t); }', 3.6e6 + i * 1e5); await pg.evaluate(SET % (h, w, sted, dist, pitch, yaw)); f0 = await pg.evaluate('(__K.step = 12, __K.f)')
            await pg.wait_for_function('f => __K.step === 0 && __K.f > f', arg=f0 + 14, timeout=900000)
            await pg.screenshot(path=os.path.join(ut, navn + '.png')); print(navn, await pg.evaluate("({hs:+G3._debug.ssAt(G3._debug.bv.x, G3._debug.bv.z)[0].toFixed(2), eye:G3._debug.eye.map(v => +v.toFixed(2)), gl:G3._debug.glErr()})"), flush=True)
        print('errors:', errs[:3]); await b.close()


def lik(mapper):
    from tegnemaal import avvik
    from PIL import Image, ImageDraw
    a, *andre = mapper; rader = []
    print('| Bilde | ' + ' | '.join('%s mot %s' % (os.path.basename(a), os.path.basename(m)) for m in andre) + ' |\n|---|' + '---|' * len(andre))
    for n in sorted(f for f in os.listdir(a) if f.endswith('.png') and f != 'ark.png'):
        c = [avvik(os.path.join(a, n), os.path.join(m, n)) if os.path.exists(os.path.join(m, n)) else None for m in andre]
        print('| %s | %s |' % (n[:-4], ' | '.join('%.1f %% / %.1f' % v if v else '–' for v in c))); rader.append(n)
    sh = Image.new('RGB', (400 * len(mapper), 250 * len(rader)))
    for j, n in enumerate(rader):
        for i, m in enumerate(mapper):
            if os.path.exists(os.path.join(m, n)): sh.paste(Image.open(os.path.join(m, n)).convert('RGB').resize((400, 250)), (i * 400, j * 250))
            ImageDraw.Draw(sh).text((i * 400 + 6, j * 250 + 4), os.path.basename(m) + ' ' + n[:-4], fill='yellow')
    sh.save(os.path.join(a, 'ark.png'))


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'bilder': asyncio.run(bilder(sys.argv[2], sys.argv[3]))
    elif len(sys.argv) > 3 and sys.argv[1] == 'lik': lik([m.rstrip('/') for m in sys.argv[2:]])
    else: raise SystemExit(__doc__)
