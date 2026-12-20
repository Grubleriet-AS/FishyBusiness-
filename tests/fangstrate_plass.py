"""The kg-an-hour line stays over the newest catch card on a phone (tilbakemelding #1604, 20.12.2026): after #1557 (19.12.2026) the
catch list (ui/05j-catchfeed.js) gave way from the top until it kept to the lowest 40 % of a portrait screen, and the kg-an-hour line
went with the oldest cards. On a shorter phone screen (Android Chrome, 384 px wide, with the browser's bars) the line was gone every
time a fish came aboard. Now the line stays as long as it does not reach the compass band or the buttons at the top; only the oldest
cards give way to the 40 % rule. In landscape the list never stands under the compass band either."""
from _env import boot, GAME3D_MIN
import asyncio, json
from playwright.async_api import async_playwright


def check(c, what, data=None):
    print(('OK   ' if c else 'FEIL ') + what + ('' if c or data is None else '  ' + json.dumps(data, ensure_ascii=False)[:500]), flush=True)


FEED = """() => { S.tut = 0; S.boat.status = 'fishing'; S.fsess = {t0:S.t - 60, kg:120};
  for (const sp of ['torsk', 'hyse', 'sei', 'lyr']) CFEED.add(sp, 3.2); CFEED.rec('torsk', 9); return 1; }"""
MEASURE = """() => { const e = document.getElementById('catchFeed'), q = e.getBoundingClientRect(), b = id => { const r = document.getElementById(id).getBoundingClientRect(); return {id, l:r.left, r:r.right, b:r.bottom, h:r.height}; };
  return {hidden:e.hidden, top:Math.round(q.top), left:Math.round(q.left), right:Math.round(q.right), n:e.querySelectorAll('.cf-c').length,
          rate:e.textContent.includes(' kg/'), own:!!e.querySelector('.cf-rate'), vw:innerWidth, vh:innerHeight, over:['compass3d', 'camBtn', 'kinoBtn', 'kbBtn'].map(b)}; }"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 384, 'height': 560}, has_touch=True, is_mobile=True)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        for vw, vh, nm in ((384, 560, 'staaende 384x560'), (384, 640, 'staaende 384x640'), (390, 844, 'staaende 390x844'), (854, 384, 'liggende 854x384')):
            await pg.set_viewport_size({'width': vw, 'height': vh})
            await pg.wait_for_timeout(800)
            await pg.evaluate(FEED)
            await pg.wait_for_timeout(900)
            r = await pg.evaluate(MEASURE)
            check(not r['hidden'] and r['n'] >= 1, nm + ': fangstkortet vises', r)
            under = [x['id'] for x in r['over'] if x['h'] and x['l'] < r['right'] and x['r'] > r['left'] and x['b'] > r['top']]
            check(not under, nm + ': lista står ikke under kompassbåndet eller knappene øverst', dict(r, under=under))
            if vh > vw:
                check(r['rate'], nm + ': kg i timen vises (egen linje eller i det nyeste kortet)', r)
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
