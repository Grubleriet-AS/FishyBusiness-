"""The people's program has a fallback (02.12.2026, view3d/18-setup.js figEnd): a Samsung Tab S7 FE (Adreno 619 through ANGLE) did not
link «modellbein», the skinned figures' program, and the whole 3D view was turned off («3D-visning støttes ikke på denne enheten»). Now
the same people are bent on the processor (12-skiff.js figBend; until 25.12.2026 the old figure stood in) and the 3D view runs. #folk2bad
gives that program a vertex shader that does not compile: the crew must be drawn all the same, bent, in one draw call each, and the wardrobe
must show its figure. Prints OK or FEIL per check."""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from _env import GAME3D_MIN, OUT, boot
from lemmer import SET, BOATS, frames
from playwright.async_api import async_playwright

def ok(c): return 'OK  ' if c else 'FEIL'

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page(viewport={'width': 240, 'height': 150}); errs, warn, toasts = [], [], []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: warn.append(m.text) if m.type == 'warning' and 'modellbein' in m.text else None)
        await boot(pg, GAME3D_MIN + ',folk2bad')
        try: await pg.wait_for_function("typeof G3 !== 'undefined' && G3.isActive && G3.isActive()", timeout=240000); act = True
        except Exception: act = False
        no3d = await pg.evaluate("() => [...document.querySelectorAll('.toast, #toast')].map(e => e.textContent).filter(t => /3D-visning/.test(t))")
        print(ok(act), 'the 3D view runs with the people\'s program failing', act)
        print(ok(not no3d), 'no «3D-visning støttes ikke»', no3d)
        print(ok(bool(warn)), 'the fallback is said (console, and cloudErr where there is a cloud)', warn[:1])
        t = (await pg.evaluate(BOATS))[1]; await pg.evaluate(SET, [t, 'arbeid', 1, -0.75, 0.6, 9]); await frames(pg, t, 3)
        n0 = await pg.evaluate("(() => { G3._debug.figStat(true); return LEMMER.fr; })()"); await frames(pg, t, 6)
        s = await pg.evaluate("Object.assign(G3._debug.figStat(), {crew:CREW3D.visible().length, fr:LEMMER.fr, gl:G3._debug.glErr()})")
        print(ok(not s['prog'] and s['crew'] >= 3 and s['figs'] >= s['crew'] * 5 and s['calls'] == s['figs'] and s['tris'] / max(1, s['figs']) > 5000 and s['bent'] > 0 and s['gl'] == 0), 'the crew are drawn, bent on the processor: every one of them in every frame, in one call each, with all their triangles', s)
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.evaluate("(() => { S.look = lookDefault(); WARD.open(); })()"); await pg.wait_for_timeout(800)
        w = await pg.evaluate("(() => { const cv = document.querySelector('.wd-cv'), g = cv.getContext('webgl'), w = cv.width, h = cv.height, a = new Uint8Array(4 * w * h); g.readPixels(0, 0, w, h, g.RGBA, g.UNSIGNED_BYTE, a); let n = 0; for (let i = 3; i < a.length; i += 4) if (a[i] > 0) n++; return Object.assign({px:n / (w * h)}, WARD.fig()); })()")
        print(ok(not w['prog'] and w['draws'] == 0 and w['bent'] > 5000 and 0.03 < w['px'] < 0.6), 'and the wardrobe shows the same figure without its program', w)
        await pg.screenshot(path=os.path.join(OUT, 'folk2fall_garderobe.png'))
        print(ok(not errs), 'no page errors', errs[:3])
        await br.close()
asyncio.run(main())
