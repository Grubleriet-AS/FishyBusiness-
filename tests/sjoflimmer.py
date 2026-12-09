"""The sea near the shore does not snap between a ripple and a grown sea (Magnus 08.12.2026, Firefox on Windows: «It keeps changing
from many small tiny waves to big more proper waves back and forth»). The wind sea's peak period at the boat (WV.Tb), which the FFT
tiles and the bands' spread are built from, came raw from the fetch where she is: off Bleik it went 5.7, 1.1, 4.5 and 0.5 s from one
30 m to the next. The boat steps 30 m at a time along the shore, 0.4 s apart, and Tb must change by less than a third between steps,
as the height and the wind do (they ease over 4 s). Prints OK or FEIL per check."""
import asyncio, math
from playwright.async_api import async_playwright
from _env import *

def check(c, what, extra=''): print(('OK  ' if c else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 800, 'height': 500})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        await pg.evaluate("""async () => { const q = P(69.2765, 15.9425); await mapNeed(q, MAPD.simR); const b = S.boat; b.status = 'idle'; b.port = null; S.plan = null; S.draft = [];
          b.pos = {x:q.x, y:q.y}; b.v = 0; S.t = Math.round((Date.UTC(2027, 4, 3, 0) + 13 * 3.6e6 - EPOCH) / 6e4); if (!G3.isActive()) G3.show(true); }""")
        await pg.wait_for_function("G3.isActive()", timeout=180000); await pg.wait_for_timeout(8000)
        r = await pg.evaluate("""async () => { const W = G3._debug.WV, b = S.boat, x0 = b.pos.x, y0 = b.pos.y, out = [], wait = ms => new Promise(r => setTimeout(r, ms));
          for (let i = 0; i < 40; i++){ b.pos = {x:x0 + i * 0.03, y:y0}; await wait(400); out.push(+W.Tb.toFixed(3)); } return out; }""")
        steps = [abs(math.log(r[i] / r[i - 1])) for i in range(1, len(r))]
        check(max(r) / min(r) > 1.5, 'the fetch along this shore does change Tb (else the test proves nothing)', '%.2f-%.2f s' % (min(r), max(r)))
        check(max(steps) < math.log(1.35), 'Tb changes by less than a third from one 30 m step to the next', 'largest step x%.2f' % math.exp(max(steps)))
        check(not errs, 'no page errors', errs[:2])
        await b.close()

asyncio.run(main())
