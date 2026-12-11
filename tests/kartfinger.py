"""The chart keeps panning and pinching after a finger's lift never reached it (tilbakemelding #330, like #277; iOS Safari).
A touch whose pointerup or pointercancel is lost (a system gesture, the app sent to the background, the page busy) left its finger in
the chart's list of pointers (ui/03-map.js `ptrs`): every new finger after it was counted as the second, so one finger pinched with the
stale point instead of panning, and two fingers were three and did nothing, until the game was started again. Here the lift of one
touch is kept from the page, and then one finger must pan the chart and two must pinch it. Prints OK or FEIL per check."""
from _env import GAME, boot
import asyncio
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


async def touch(cdp, kind, pts):
    await cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(pts)]})


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing'])
        ctx = await b.new_context(viewport={'width': 1280, 'height': 800}, has_touch=True)
        pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate("() => { S.settings.plotter = false; openPlotter(); renderBase(); }")
        await pg.wait_for_function("document.body.classList.contains('vplot')", timeout=60000)
        home = await pg.evaluate("PORTS[0].p")
        await pg.evaluate("([x, y]) => { view.cx = x; view.cy = y; view.z = MAP_H / 20; applyView(); scheduleStatic(); }", [home['x'], home['y']])
        await pg.wait_for_timeout(300)
        r = await pg.evaluate("(() => { const q = svg.getBoundingClientRect(); return {x:q.x + q.width / 2, y:q.y + q.height / 2}; })()")
        x, y = r['x'], r['y']

        # one touch whose lift the page never gets: the pointerup is stopped at the window before the chart sees it
        await pg.evaluate("() => { const f = e => { e.stopImmediatePropagation(); window.removeEventListener('pointerup', f, true); }; window.addEventListener('pointerup', f, true); }")
        await touch(cdp, 'touchStart', [(x + 150, y + 80)])
        for k in range(1, 6):
            await touch(cdp, 'touchMove', [(x + 150 - 10 * k, y + 80)]); await asyncio.sleep(0.03)
        await touch(cdp, 'touchEnd', []); await asyncio.sleep(0.3)

        # then one finger pans
        v0 = await pg.evaluate("({cx:view.cx, cy:view.cy, z:view.z, px:view.px})")
        await touch(cdp, 'touchStart', [(x, y)])
        for k in range(1, 11):
            await touch(cdp, 'touchMove', [(x - 20 * k, y - 10 * k)]); await asyncio.sleep(0.03)
        await touch(cdp, 'touchEnd', []); await asyncio.sleep(0.3)
        v = await pg.evaluate("({cx:view.cx, cy:view.cy, z:view.z, n:S.draft.length})")
        dx, dy = (v['cx'] - v0['cx']) * v0['px'], (v['cy'] - v0['cy']) * v0['px']
        check(abs(dx - 200) < 12 and abs(dy - 100) < 12 and abs(v['z'] / v0['z'] - 1) < 0.01,
              'etter en berøring der løftet ble borte: én finger drar kartet 200 x 100 px og zoomer ikke', (round(dx), round(dy), round(v['z'] / v0['z'], 3)))

        # and two fingers pinch it (from 400 to 200 px apart: half the zoom)
        z0 = await pg.evaluate("view.z")
        await touch(cdp, 'touchStart', [(x - 200, y), (x + 200, y)])
        for k in range(1, 11):
            s = 200 - 10 * k
            await touch(cdp, 'touchMove', [(x - s, y), (x + s, y)]); await asyncio.sleep(0.03)
        await touch(cdp, 'touchEnd', []); await asyncio.sleep(0.3)
        z = await pg.evaluate("view.z")
        check(abs(z / z0 - 0.5) < 0.05, 'etter en berøring der løftet ble borte: to fingre knipser kartet ut til halvparten', round(z / z0, 3))
        left = await pg.evaluate("ptrs.size")
        check(left == 0, 'ingen fingre står igjen i kartets liste etter at alle er løftet', left)
        print('sidefeil:', errs)
        await b.close()

asyncio.run(main())
