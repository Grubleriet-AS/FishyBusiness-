"""The catch cards keep to their corner (tilbakemelding #1557, 19.12.2026): on a phone the four cards and the kg-an-hour line over them
(ui/05j-catchfeed.js) stood up to the middle of the picture. In portrait (390 x 844) they reached the middle of the right side, over the
boat; in landscape (844 x 390) up over the camera, film and shop buttons at the right and out over the top of the screen. On a PC the
screen is tall enough and all four cards still show. Here four species and a record come aboard at once in each format."""
from _env import boot, GAME3D_MIN
import asyncio, json
from playwright.async_api import async_playwright


def check(c, what, data=None):
    print(('OK   ' if c else 'FEIL ') + what + ('' if c or data is None else '  ' + json.dumps(data, ensure_ascii=False)[:400]), flush=True)


FEED = """() => { S.tut = 0; S.boat.status = 'fishing'; S.fsess = {t0:S.t - 60, kg:120};
  for (const sp of ['torsk', 'hyse', 'sei', 'lyr']) CFEED.add(sp, 3.2); CFEED.rec('torsk', 9); return 1; }"""
MEASURE = """() => { const e = document.getElementById('catchFeed'), q = e.getBoundingClientRect(), b = id => { const r = document.getElementById(id).getBoundingClientRect(); return {l:r.left, r:r.right, b:r.bottom}; };
  return {hidden:e.hidden, top:Math.round(q.top), bottom:Math.round(q.bottom), left:Math.round(q.left), right:Math.round(q.right), n:e.querySelectorAll('.cf-c').length,
          vw:innerWidth, vh:innerHeight, btn:['camBtn', 'kinoBtn', 'kbBtn'].map(b)}; }"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        for vw, vh, nm in ((390, 844, 'staaende'), (844, 390, 'liggende'), (1280, 800, 'pc')):
            await pg.set_viewport_size({'width': vw, 'height': vh})
            await pg.wait_for_timeout(800)
            await pg.evaluate(FEED)
            await pg.wait_for_timeout(900)
            r = await pg.evaluate(MEASURE)
            check(not r['hidden'] and r['n'] >= 1, nm + ': fangstkortet vises', r)
            check(r['top'] >= 0, nm + ': kortene går ikke ut over toppen av skjermen', r)
            under = [x for x in r['btn'] if x['l'] < r['right'] and x['r'] > r['left'] and x['b'] > r['top']]
            check(not under, nm + ': kortene står ikke over knappene til høyre (kamera, film, butikk)', r)
            if vh > vw:
                check(r['top'] >= 0.6 * vh, nm + ': kortene står under midten av bildet, ikke over båten', r)
            if nm == 'pc':
                check(r['n'] == 4, nm + ': på en stor skjerm vises alle fire kortene som før', r)
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
