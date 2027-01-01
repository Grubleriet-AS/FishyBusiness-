"""The chart's pinch never zooms the page (tilbakemelding #2179, Samsung Internet on Android).
A browser set to force zoom lets a pinch scale the page whatever the viewport and `touch-action` say: the pinch on the chart blew the page
up, most of the screen and its buttons lay outside, and nothing brought it back but a restart. That setting cannot be turned on in the
test's Chromium, so what it does is laid in by hand: a viewport that may be scaled, and `touch-action:pinch-zoom` on the chart and the 3D
canvas. Then two fingers must zoom the chart and not the page, and a page that is zoomed already must go back with a pinch on the
chart. Prints OK or FEIL per check."""
from _env import GAME, boot
import asyncio
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra != '' else ''))


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing'])
        for name, w, h in (('stående telefon', 384, 798), ('liggende nettbrett', 1280, 800)):
            ctx = await b.new_context(viewport={'width': w, 'height': h}, has_touch=True, is_mobile=True)
            pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg)
            await pg.evaluate("() => { S.settings.plotter = false; openPlotter(); renderBase(); }")
            await pg.wait_for_function("document.body.classList.contains('vplot')", timeout=60000)
            await pg.evaluate("""() => { document.querySelector('meta[name=viewport]').content = 'width=device-width, initial-scale=1, minimum-scale=1, maximum-scale=5';
              for (const id of ['map', 'gl']) document.getElementById(id).style.touchAction = 'pinch-zoom'; }""")
            await pg.wait_for_timeout(500)
            x, y = w * 0.5, h * 0.45

            async def touch(kind, pts):
                await cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [{'x': a, 'y': c, 'id': i} for i, (a, c) in enumerate(pts)]})

            async def pinch(a, c):   # one finger down and dragged a little, then the second: from a to c px on each side of the middle
                await touch('touchStart', [(x - a, y + 20)])
                for k in range(1, 5):
                    await touch('touchMove', [(x - a, y + 20 - 5 * k)]); await asyncio.sleep(0.03)
                await touch('touchStart', [(x - a, y), (x + a, y)])
                for k in range(1, 11):
                    s = a + (c - a) * k / 10
                    await touch('touchMove', [(x - s, y), (x + s, y)]); await asyncio.sleep(0.03)
                await touch('touchEnd', []); await asyncio.sleep(0.5)

            z0 = await pg.evaluate("view.z"); await pinch(50, 100)
            r = await pg.evaluate("({s:visualViewport.scale, z:view.z, n:ptrs.size})")
            check(r['s'] < 1.01, name + ': to fingre på kartet zoomer ikke siden', round(r['s'], 2))
            check(abs(r['z'] / z0 - 2) < 0.1 and r['n'] == 0, name + ': og kartet zoomer inn til det dobbelte', (round(r['z'] / z0, 2), r['n']))

            # a page zoomed some other way (a pinch on a panel): the browser has the pinch on the chart, and the page goes back
            await cdp.send('Emulation.setPageScaleFactor', {'pageScaleFactor': 2}); await pg.wait_for_timeout(400)
            s0 = await pg.evaluate("visualViewport.scale")
            x, y = w * 0.5, h * 0.5; await pinch(120, 25)
            s = await pg.evaluate("visualViewport.scale")
            check(s0 > 1.5 and s < 1.05, name + ': en side som alt er zoomet, går tilbake med to fingre på kartet', (round(s0, 2), round(s, 2)))

            # the 3D canvas, laid over everything here (no 3D frame is drawn in this test)
            await cdp.send('Emulation.setPageScaleFactor', {'pageScaleFactor': 1}); await pg.wait_for_timeout(300)
            await pg.evaluate("() => { const c = document.getElementById('gl'); c.hidden = false; c.style.zIndex = 9999; }")
            on = await pg.evaluate("([x, y]) => document.elementFromPoint(x, y).id", [x, y]); await pinch(50, 100)
            s = await pg.evaluate("visualViewport.scale")
            check(on == 'gl' and s < 1.01, name + ': to fingre på 3D-bildet zoomer ikke siden', (on, round(s, 2)))
            print('sidefeil:', errs); await ctx.close()
        await b.close()

asyncio.run(main())
