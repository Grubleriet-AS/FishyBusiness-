"""The people's program has a fallback (02.12.2026, view3d/18-setup.js figEnd): a Samsung Tab S7 FE (Adreno 619 through ANGLE) did not
link «modellbein», the skinned figures' program, and the whole 3D view was turned off («3D-visning støttes ikke på denne enheten»). Now
the figures are drawn as before and the 3D view runs. #folk2bad gives that program a vertex shader that does not compile. Prints OK or
FEIL per check."""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright

def ok(c): return 'OK  ' if c else 'FEIL'

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page(viewport={'width': 1280, 'height': 800}); errs, warn, toasts = [], [], []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: warn.append(m.text) if m.type == 'warning' and 'modellbein' in m.text else None)
        await boot(pg, GAME3D_MIN + ',folk2bad')
        try: await pg.wait_for_function("typeof G3 !== 'undefined' && G3.isActive && G3.isActive()", timeout=240000); act = True
        except Exception: act = False
        no3d = await pg.evaluate("() => [...document.querySelectorAll('.toast, #toast')].map(e => e.textContent).filter(t => /3D-visning/.test(t))")
        print(ok(act), 'the 3D view runs with the people\'s program failing', act)
        print(ok(not no3d), 'no «3D-visning støttes ikke»', no3d)
        print(ok(bool(warn)), 'the fallback is said (console, and cloudErr where there is a cloud)', warn[:1])
        print(ok(not errs), 'no page errors', errs[:3])
        await br.close()
asyncio.run(main())
