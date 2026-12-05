# The naust's WebGL context lost and given back (ui/09c-naust3d.js, klynge:daf65574): on phones the browser takes a context back when
# the page is hidden or the GPU is short of memory, and gives it back after. That is normal: no console error, no page error when the
# room is tapped while it is gone, the room built again when it comes back with the naust open, and the naust in 3D again (not the flat
# page for the rest of the session) when it is opened after a loss while it was closed. Same as the pub (tests/pubgltap.py).
import asyncio, json
from playwright.async_api import async_playwright
from _env import *
ok = lambda c: 'OK  ' if c else 'FEIL'

async def tap(pg, x, y):
    s = await pg.context.new_cdp_session(pg)
    await s.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
    await s.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})

LOSE = "(() => { const x = document.querySelector('#naust3 canvas').getContext('webgl').getExtension('WEBGL_lose_context'); window._nLC = x; x.loseContext(); })()"
BACK = "window._nLC.restoreContext()"
STATE = "JSON.stringify({on:NAUST3D.isOpen(), a:!!NAUST3D.anchors})"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        ctx = await b.new_context(viewport={'width': 1000, 'height': 640}, has_touch=True); pg = await ctx.new_page(); errs = []; cons = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: cons.append(m.text) if m.type == 'error' and 'naust 3d' in m.text else None)
        await boot(pg, GAME3D_MIN)
        await pg.evaluate("""(async () => { const F = portById('finnsnes'); await mapNeed(F.p, MAPD.simR); S.home = 'finnsnes'; S.naust = null; naustSite(); S.tut = 0; S.cash = 100000;
          S.plan = null; S.draft = []; dock('finnsnes', 'naust'); renderActs(); })()""")
        await pg.wait_for_function("typeof MODELS === 'undefined' || MODELS.done", timeout=120000)
        r = await pg.evaluate("NAUST3D.open()"); await pg.wait_for_timeout(2500)
        st = json.loads(await pg.evaluate(STATE))
        print(ok(r and st['on'] and st['a']), 'naustet åpner i 3D', st)
        # lost with the naust open: no error in the console, and a tap on the room while it is gone is no page error
        await pg.evaluate(LOSE); await pg.wait_for_timeout(500)
        await tap(pg, 500, 380); await pg.wait_for_timeout(400)
        print(ok(not cons), 'et tap av konteksten er ingen feil i konsollen', cons)
        print(ok(not errs), 'trykk i naustet mens konteksten er borte gir ingen sidefeil', errs[:2])
        # given back with the naust open: the room is built again
        await pg.evaluate(BACK); await pg.wait_for_timeout(1500)
        st = json.loads(await pg.evaluate(STATE))
        print(ok(st['on'] and st['a']), 'rommet bygges igjen når konteksten kommer tilbake', st)
        # lost with the naust closed, opened before it is back, then opened again after: the 3D room, not the flat page for good
        await pg.evaluate("NAUST3D.close()"); await pg.wait_for_timeout(300)
        await pg.evaluate(LOSE); await pg.wait_for_timeout(500)
        r1 = await pg.evaluate("NAUST3D.open()"); await pg.wait_for_timeout(800)
        await pg.evaluate("NAUST3D.close(); PHONE.show(false)"); await pg.wait_for_timeout(300)
        await pg.evaluate(BACK); await pg.wait_for_timeout(1000)
        r2 = await pg.evaluate("NAUST3D.open()"); await pg.wait_for_timeout(2500)
        st = json.loads(await pg.evaluate(STATE))
        print(ok(r2 and st['on'] and st['a']), 'naustet åpner i 3D igjen etter et tap mens det var lukket', {'mens borte': r1, 'etter': r2, **st})
        print(ok(not cons and not errs), 'sidefeil', errs[:3], 'konsoll', cons[:3])
        await b.close()

asyncio.run(main())
