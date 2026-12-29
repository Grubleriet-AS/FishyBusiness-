"""The camera in 3D keeps turning with one finger after a finger's lift never reached it (tilbakemelding #1855, as the chart in #330).
A touch whose pointerup or pointercancel is lost (iOS: a system gesture, the Control Centre pulled down to start a screen recording)
left its finger in the view's list of pointers (view3d/25-controls.js `ptr`): every new finger was counted as the second, so one finger
zoomed against the stale point and never turned the camera. Here the lift of one touch is kept from the page, and then one finger must
turn the camera and two must zoom it, round the boat and on the bridge. Prints OK or FEIL per check.
NOT REGISTERED in tests/run.py, so neither the regression nor `run.py changed` runs it: it came with an automatic fix, and those may not
touch run.py (tools/feilretting/RUTINE.md, point 5; the gate stops it). It belongs in D3 (it draws 3D), and in COVER for
src/js/view3d/25-controls.js and for itself, beside kamerasnudd. Whoever enters it there takes this paragraph out.
Until then: python3 tests/kamerafinger.py."""
import asyncio
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK   ' if ok else 'FEIL ') + what + '  ' + str(extra), flush=True)


async def touch(cdp, kind, pts):
    await cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(pts)]})


async def swipe(pg, cdp, a, b):
    """The fingers from the points a to the points b in five steps, then lifted."""
    await touch(cdp, 'touchStart', a)
    for k in range(1, 6):
        await touch(cdp, 'touchMove', [(p[0] + (q[0] - p[0]) * k / 5, p[1] + (q[1] - p[1]) * k / 5) for p, q in zip(a, b)])
    await touch(cdp, 'touchEnd', []); await pg.wait_for_timeout(150)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        ctx = await br.new_context(viewport={'width': 900, 'height': 600}, has_touch=True); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        await pg.evaluate("G3.show(true)"); await pg.wait_for_function("G3.isActive() && B3D.res", timeout=600000); await pg.wait_for_timeout(500)
        cdp = await ctx.new_cdp_session(pg)
        x, y = 450, 300
        for helm, where in ((False, 'rundt båten'), (True, 'på brua')):
            reset = "(h) => { const c = G3._debug.cam; c.helm = h; c.yaw = 0.5; c.pitch = 0.3; c.hy = 0; c.hp = 0; c.zoom = h ? 2 : 1; c.dist = 40; }"
            read = "(h) => { const c = G3._debug.cam; return h ? [c.hy, c.zoom / 2] : [c.yaw - 0.5, 40 / c.dist]; }"   # how far it turned, and how much nearer it came
            await pg.evaluate(reset, helm); await swipe(pg, cdp, [(x, y)], [(x + 120, y)]); turn0 = (await pg.evaluate(read, helm))[0]
            check(turn0 < -0.05, 'før: én finger dreier kameraet ' + where, round(turn0, 3))
            # one touch whose lift the page never gets: stopped at the window before the view sees it
            await pg.evaluate("() => { window._lost = 0; const f = e => { window._lost++; e.stopImmediatePropagation(); window.removeEventListener('pointerup', f, true); }; window.addEventListener('pointerup', f, true); }")
            await swipe(pg, cdp, [(x + 150, y + 80)], [(x + 100, y + 80)])
            check(await pg.evaluate("window._lost") == 1, 'løftet av fingeren ble holdt unna spillet ' + where)
            await pg.evaluate(reset, helm); await swipe(pg, cdp, [(x, y)], [(x + 120, y)]); t, z = await pg.evaluate(read, helm)
            check(abs(t - turn0) < 0.02 and abs(z - 1) < 0.01, 'etter et løft som ble borte: én finger dreier kameraet som før og zoomer ikke ' + where, (round(t, 3), round(z, 3)))
            await pg.evaluate(reset, helm); await swipe(pg, cdp, [(x - 60, y), (x + 60, y)], [(x - 90, y), (x + 90, y)]); t, z = await pg.evaluate(read, helm)
            check(abs(z - 1.5) < 0.05 and abs(t) < 0.02, 'to fingre zoomer 1,5 ganger og dreier ikke ' + where, (round(t, 3), round(z, 3)))
        check(errs == [], 'sidefeil []', errs[:3])
        await br.close()

asyncio.run(main())
