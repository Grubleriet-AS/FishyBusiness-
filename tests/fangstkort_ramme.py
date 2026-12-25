"""The catch card stays at the bottom right when the page's own frame moves (tilbakemelding #1618, 20.12.2026): on an iPhone in portrait
(Safari) the catch card (ui/05j-catchfeed.js) stood at the top right in 3D, over the compass band and the buttons at the right. The list
was placed against the page (position:absolute in #app, the document's frame), while the compass band and the buttons stand in the fixed
frame of the screen (main{position:fixed}). Safari can let those two frames part (the page scrolled under the fixed frame, a late size
after a turn, the bars that come and go), and then the list went with the page, up over the instruments. This test shifts the page
under the fixed frame the way that happens (a tall page, scrolled down), and checks that the list still stands in the lower part of
the screen, beside nothing at the top. Not tried on an iPhone: Chromium shows only the shift, not Safari itself."""
from _env import boot, GAME3D_MIN
import asyncio, json
from playwright.async_api import async_playwright


def check(c, what, data=None):
    print(('OK   ' if c else 'FEIL ') + what + ('' if c or data is None else '  ' + json.dumps(data, ensure_ascii=False)[:500]), flush=True)


FEED = """() => { S.tut = 0; S.boat.status = 'fishing'; S.fsess = {t0:S.t - 60, kg:120}; CFEED.add('torsk', 3.2); return 1; }"""
SHIFT = """(dy) => { let s = document.getElementById('tShift'); if (!s){ s = document.createElement('div'); s.id = 'tShift';
  s.style.cssText = 'position:absolute;left:0;top:0;width:1px;height:400vh;pointer-events:none'; document.body.appendChild(s); }
  document.documentElement.style.overflow = 'visible'; document.body.style.overflow = 'visible'; window.scrollTo(0, dy); return Math.round(scrollY); }"""
MEASURE = """() => { const e = document.getElementById('catchFeed'), q = e.getBoundingClientRect(), b = id => { const r = document.getElementById(id).getBoundingClientRect(); return {id, l:r.left, r:r.right, b:r.bottom, h:r.height}; };
  return {hidden:e.hidden, top:Math.round(q.top), bottom:Math.round(q.bottom), left:Math.round(q.left), right:Math.round(q.right), n:e.querySelectorAll('.cf-c').length,
          vw:innerWidth, vh:innerHeight, sy:Math.round(scrollY), over:['compass3d', 'camBtn', 'kinoBtn', 'kbBtn'].map(b)}; }"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 402, 'height': 812}, has_touch=True, is_mobile=True)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        for dy, nm in ((0, 'staaende 402x812'), (520, 'staaende 402x812, siden forskjøvet 520 px under skjermen')):
            sy = await pg.evaluate(SHIFT, dy)
            await pg.wait_for_timeout(500)
            await pg.evaluate(FEED)
            await pg.wait_for_timeout(900)
            r = await pg.evaluate(MEASURE)
            if dy: check(sy > 200, nm + ': siden er forskjøvet (prøven gjelder)', r)
            check(not r['hidden'] and r['n'] >= 1, nm + ': fangstkortet vises', r)
            check(r['top'] >= r['vh'] * 0.6 - 1 and r['bottom'] <= r['vh'], nm + ': lista står i den nederste delen av skjermen', r)
            under = [x['id'] for x in r['over'] if x['h'] and x['l'] < r['right'] and x['r'] > r['left'] and x['b'] > r['top']]
            check(not under, nm + ': lista står ikke under kompassbåndet eller knappene øverst', dict(r, under=under))
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
