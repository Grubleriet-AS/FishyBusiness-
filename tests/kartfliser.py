"""The chart's tiles give their memory back when they are dropped (klynge:730786ec, 24.12.2026). The chart is painted in tiles, each on a
canvas of its own. A zoom drops them all, a fine tile takes the coarse one's place, a long drag pushes the oldest out, and a pack that
comes drops those painted without it. A dropped canvas kept its pixels until the browser collected garbage, which Safari puts off: with an
iPhone's screen in Chromium 4 s of zooming made some 300 canvases, and up to 390 stood with 24 in use. Now a dropped tile's canvas is
set to 0 x 0 at once. Every canvas chartTile makes is kept here, so the check does not depend on when the browser collects.
This shows the memory being given back, not the crash on an iPhone, which cannot be run here.
Checks, after each of the four: every tile dropped is 0 x 0, those in use have their pixels, and the chart has no empty pixel; no page errors.
KYST_LITE=1 python3 tests/kartfliser.py. Prints OK or FEIL."""
import asyncio, json
from playwright.async_api import async_playwright
from _env import GAME, boot


def check(c, what, extra=''): print(('OK  ' if c else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


HOOK = "() => { window.__cv = []; const f = chartTile; chartTile = (...a) => { const t = f(...a); __cv.push(t.cv); return t; }; }"
STATE = """() => { const use = new Set([...CT.tiles.values()].map(t => t.cv)), d = chartCv.getContext('2d').getImageData(0, 0, chartCv.width, chartCv.height).data;
  let left = 0, mb = 0, bad = 0, empty = 0; for (const c of __cv){ const n = c.width * c.height; if (use.has(c)){ if (!n) bad++; } else if (n){ left++; mb += n * 4 / 1048576; } }
  for (let i = 3; i < d.length; i += 4 * 97) if (d[i] < 255) empty++;
  return {laget:__cv.length, i_bruk:use.size, ikke_sluppet:left, MB:Math.round(mb * 10) / 10, i_bruk_tomme:bad, tomme_piksler:empty}; }"""
DONE = "CT.v && !CT.job.length && !CT.came"


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await (await b.new_context(viewport={'width': 430, 'height': 932}, device_scale_factor=3, has_touch=True, is_mobile=True)).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME)
        await pg.evaluate(HOOK); await pg.evaluate("() => openPlotter()"); await pg.wait_for_timeout(500)
        await pg.wait_for_function(DONE, timeout=60000)

        async def look(what, low):
            await pg.wait_for_timeout(500); await pg.wait_for_function(DONE, timeout=60000)
            s = await pg.evaluate(STATE)
            check(s['laget'] >= low and s['i_bruk'] > 0 and s['ikke_sluppet'] == 0 and s['i_bruk_tomme'] == 0 and s['tomme_piksler'] == 0, what, s)
            await pg.evaluate("() => { __cv = [...CT.tiles.values()].map(t => t.cv); }")   # (each step answers for its own)

        await look('kartet åpnet: de grove flisene er sluppet når de fine har tatt plassen', 20)
        for f in (1.35, 1.35, 1.35, 1 / 1.35, 1 / 1.35, 1 / 1.35):
            await pg.evaluate("f => { view.z *= f; applyView(); }", f); await pg.wait_for_timeout(400)
        await look('zoom inn og ut: flisene fra de forrige zoomene er sluppet', 60)
        await pg.evaluate("() => { window.__x = view.cx; }")
        for i in range(45):
            await pg.evaluate("i => { view.cx = __x + (i % 15) * 200 / view.px; view.cy += i % 15 ? 0 : 400 / view.px; applyView(); }", i); await pg.wait_for_timeout(120)
        await look('dratt langt: de eldste flisene over taket er sluppet', 121)
        n = await pg.evaluate("() => { let n = 0; for (const t of CT.tiles.values()) if (n < 12){ t.prov = true; t.wait = []; n++; } chartCame({kind:'sim'}); return n; }")
        await pg.wait_for_timeout(700)
        await look('en kartpakke kom: flisene som ventet på den, er sluppet', n)
        check(not errs, 'ingen sidefeil', errs[:5])
        await b.close()

asyncio.run(main())
