"""The 3D view keeps pinching after a finger's lift never reached it (tilbakemelding #1427; the chart's own guard is #330, like #277;
iOS Safari). A touch whose pointerup or pointercancel is lost (a system gesture, the app sent to the background) left its finger in the
3D view's list of pointers (view3d/25-controls.js `ptr`): every new finger after it was counted as the second, so two fingers were three
and did not zoom, until the game was started again. Here the lift of one touch is kept from the page, and then two fingers must still
zoom the camera as they did before. Prints OK or FEIL per check."""
from _env import GAME3D_MIN, boot
import asyncio
from playwright.async_api import async_playwright

ZOOM = "(G3._debug.cam.helm ? 1 / G3._debug.cam.zoom : G3._debug.cam.dist)"   # smaller is nearer, on deck and at the helm alike


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


async def touch(cdp, kind, pts):
    await cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(pts)]})


async def pinch(pg, cdp, x, y):
    # two fingers from 120 to 240 px apart: the camera twice as near (from where it starts, so the second pinch is not stopped by
    # the nearest the camera may come)
    await pg.evaluate("G3.reset()"); d0 = await pg.evaluate(ZOOM)
    await touch(cdp, 'touchStart', [(x - 60, y), (x + 60, y)])
    for k in range(1, 11):
        s = 60 + 6 * k
        await touch(cdp, 'touchMove', [(x - s, y), (x + s, y)]); await asyncio.sleep(0.05)
    await touch(cdp, 'touchEnd', []); await asyncio.sleep(0.3)
    return await pg.evaluate(ZOOM) / d0


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--disable-gpu-compositing'])
        ctx = await b.new_context(viewport={'width': 402, 'height': 812}, has_touch=True, is_mobile=True)
        pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        await pg.wait_for_function("G3.isActive()", timeout=120000)
        r = await pg.evaluate("(() => { const q = document.getElementById('gl').getBoundingClientRect(); return {x:q.x + q.width / 2, y:q.y + q.height * 0.6}; })()")
        x, y = r['x'], r['y']
        hit = await pg.evaluate("([a, b]) => document.elementFromPoint(a, b).id", [x, y])
        check(hit == 'gl', 'fingrene treffer 3D-bildet', hit)

        f = await pinch(pg, cdp, x, y)
        check(abs(f - 0.5) < 0.05, 'to fingre zoomer kameraet inn til det halve', round(f, 3))

        # one touch whose lift the page never gets: the pointerup is stopped at the window before the 3D view sees it
        await pg.evaluate("() => { const f = e => { e.stopImmediatePropagation(); window.removeEventListener('pointerup', f, true); }; window.addEventListener('pointerup', f, true); }")
        await touch(cdp, 'touchStart', [(x + 50, y + 80)]); await touch(cdp, 'touchMove', [(x + 40, y + 80)]); await touch(cdp, 'touchEnd', [])
        await asyncio.sleep(0.3)

        f = await pinch(pg, cdp, x, y)
        check(abs(f - 0.5) < 0.05, 'etter en berøring der løftet ble borte: to fingre zoomer kameraet inn til det halve', round(f, 3))
        print('sidefeil:', errs)
        await b.close()

asyncio.run(main())
