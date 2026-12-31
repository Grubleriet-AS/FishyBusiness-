"""The 3D camera keeps turning and pinching after a finger's lift never reached it (tilbakemelding #2141; the chart had the same, #330,
tests/kartfinger.py). A touch whose pointerup or pointercancel is lost (iOS: a system gesture, the app sent away) left its finger in the
canvas' list (view3d/25-controls.js `ptr`): the next finger was counted as the second and zoomed instead of turning, and two fingers were
three and did nothing. Here the lift of one touch is kept from the page, outside the boat and on the bridge, and then one finger must
turn the camera and two must zoom it. python3 tests/knip3d.py. Prints OK or FEIL per check."""
import asyncio
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright

X, Y = 450, 300


def check(ok, what, extra=''):
    print(('OK   ' if ok else 'FEIL ') + what + '  ' + str(extra), flush=True)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        ctx = await b.new_context(viewport={'width': 900, 'height': 600}, has_touch=True)
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        await pg.evaluate("G3.show(true)"); await pg.wait_for_function("G3.isActive() && B3D.res", timeout=600000); await pg.wait_for_timeout(500)
        cdp = await ctx.new_cdp_session(pg)
        over = await pg.evaluate("([x, y]) => [-100, 0, 100, 120].map(d => document.elementFromPoint(x + d, y).id)", [X, Y])
        check(all(i == 'gl' for i in over), 'fingrene treffer 3D-bildet', over)

        async def touch(kind, pts):
            await cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(pts)]})

        async def gesture(path):
            await touch('touchStart', path[0])
            for q in path[1:]: await touch('touchMove', q)
            await touch('touchEnd', []); await pg.wait_for_timeout(150)

        one = [[(X + 24 * k, Y)] for k in range(6)]                                  # 120 px to the right
        two = [[(X - 50 - 10 * k, Y), (X + 50 + 10 * k, Y)] for k in range(6)]       # from 100 to 200 px apart
        cam = "(() => { const c = G3._debug.cam; return {yaw:c.yaw, dist:c.dist, hy:c.hy, zoom:c.zoom}; })()"

        async def round_(helm, name):
            await pg.evaluate("(h) => { const c = G3._debug.cam; c.helm = h; c.yaw = 0.5; c.pitch = 0.3; c.hy = 0; c.hp = 0; c.zoom = 1; c.dist = 40; }", helm)
            a = await pg.evaluate(cam); await gesture(one); c = await pg.evaluate(cam)
            turn = c['hy'] - a['hy'] if helm else c['yaw'] - a['yaw']; want = -0.6 if helm else -0.72
            still = c['zoom'] / a['zoom'] if helm else c['dist'] / a['dist']
            check(abs(turn - want) < 0.03 and abs(still - 1) < 0.01, name + ': én finger snur kameraet og zoomer ikke', (round(turn, 3), round(still, 3)))
            await gesture(two); d = await pg.evaluate(cam)
            z = d['zoom'] / c['zoom'] if helm else c['dist'] / d['dist']
            check(abs(z - 2) < 0.1, name + ': to fingre zoomer til det dobbelte', round(z, 3))

        for helm, where in ((False, 'rundt båten'), (True, 'på brua')):
            await round_(helm, where + ', før')
            # one touch whose lift the page never gets: stopped at the window before the canvas sees it
            await pg.evaluate("window.addEventListener('pointerup', e => e.stopImmediatePropagation(), {capture:true, once:true})")
            await gesture(one)
            await round_(helm, where + ', etter et løft som ble borte')
        print('sidefeil:', errs)
        await b.close()

asyncio.run(main())
