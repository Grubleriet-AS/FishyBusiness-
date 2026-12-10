"""The deck's points are see-through (tilbakemelding #472, 09.12.2026): the cigarette smoke, the deck hose's water and the wet spots
on the deck (and the blood of the bleeding, drawn by the same view3d/09-landing-deck.js dkBloodDraw) are soft points with an alpha
that fades. Drawn without blending and with the depth written, every point was a hard, opaque disc in the middle of the solid
drawing: a grey or dark dot that blinked and moved by the boat while the crew fished. The check watches the GL state at each
point draw of those colours while the crew smoke and hose the deck (SJOBEIN.test puts them in the pose): blending on, the depth not
written. And after the points the state is given back (the next draw of the people's model program has no blending).

  python3 tests/punktblanding.py           prints OK or FEIL per line
"""
from _env import boot, GAME3D_MIN
import asyncio, sys
from playwright.async_api import async_playwright
from lemmer import SET, BOATS, frames, check

URL = GAME3D_MIN + ',folk2'

# every POINTS draw with the colour last set (drawPts sets uCol after uOff) and the blend and depth-write state; and whether the
# first triangles drawn after one of the deck's (K) still had blending on or the depth not written (the state left behind)
HOOK = """((K) => { const R = window.__PTS = {pts:[], leak:0, tri:0}, ours = c => K.some(k => k.every((x, i) => Math.abs(x - c[i]) < 0.011)); let col = null, after = false;
  for (const C of [window.WebGLRenderingContext, window.WebGL2RenderingContext]){ if (!C) continue; const P = C.prototype, u3 = P.uniform3fv, da = P.drawArrays;
    P.uniform3fv = function(l, v){ col = v; return u3.call(this, l, v); };
    P.drawArrays = function(mode, a, n){
      if (mode === this.POINTS && col && R.pts.length < 4000){ const c = Array.from(col).map(x => +x.toFixed(2)); R.pts.push({c, b:this.isEnabled(this.BLEND), d:this.getParameter(this.DEPTH_WRITEMASK)}); if (ours(c)) after = true; }
      else if (mode === this.TRIANGLES && after){ after = false; R.tri++; if (this.isEnabled(this.BLEND) || !this.getParameter(this.DEPTH_WRITEMASK)) R.leak++; }
      return da.call(this, mode, a, n); }; } })"""

COLS = {'røyk': [0.78, 0.78, 0.76], 'spylevann': [0.8, 0.88, 0.95], 'våt dørk': [0.7, 0.8, 0.9]}


async def run():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 480, 'height': 360}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, URL); await pg.wait_for_function("G3.isActive()", timeout=180000)
        t = (await pg.evaluate(BOATS))[0]
        await pg.evaluate(SET, [t, 'pause', 1, -0.9, 0.3, 6]); await frames(pg, t, 2)
        try: await pg.wait_for_function("CREW3D.agents().filter(a => a.mode === 'at').length >= 1", timeout=240000)
        except Exception: pass
        await pg.evaluate(HOOK, list(COLS.values()))
        # (the smoke: a breath after each draw, at the man's own beat t where it drifts off, view3d/08-plants.js; then the hose over the deck)
        for task, T in (('smoke', 5.89), ('smoke', 6.1), ('hose', 101.0), ('hose', 101.4)):
            await pg.evaluate("([task, T]) => { SJOBEIN.test = {roll:0, pitch:0, T, t:T, task}; }", [task, T]); await frames(pg, t, 2 if task == 'smoke' else 6)   # (the wet deck: a spot every 0.35 s under the jet)
        await pg.evaluate("SJOBEIN.test = null")
        R = await pg.evaluate("window.__PTS")
        near = lambda a, b: all(abs(x - y) < 0.011 for x, y in zip(a, b))
        print('båt:', t, ' punkttegninger:', len(R['pts']))
        for nm, c in COLS.items():
            L = [q for q in R['pts'] if near(q['c'], c)]
            bad = [q for q in L if not q['b'] or q['d']]
            check(len(L) > 0 and not bad, '%s tegnes med blanding og uten dybdeskriving' % nm, {'n': len(L), 'feil': len(bad), 'eks': bad[:1]})
        check(R['tri'] > 0 and R['leak'] == 0, 'tilstanden gis tilbake etter punktene (neste trekanter uten blanding, med dybdeskriving)', {'tri': R['tri'], 'lekk': R['leak']})
        check(not errs, 'sidefeil', errs[:3])
        await br.close()


asyncio.run(run())
