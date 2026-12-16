# The pub's own WebGL canvas on a device whose 3D has fallen to its lowest level (tilbakemelding #1338: the phone froze now and then when
# the pub was opened in harbour). The world's view draws one pixel a point there (QUAL.dpr[0], view3d/00-head.js) because the device
# cannot hold more; the pub drew up to two a point with multisampling on top of the world's context, four times the pixels and their
# samples. On the lowest level the pub follows the device: one pixel a point and no multisampling; on a higher level two as before.
import asyncio, json
from playwright.async_api import async_playwright
from _env import *
ok = lambda c: 'OK  ' if c else 'FEIL'

OPEN = "doAct({dataset:{act:'pub'}, disabled:false})"
SIZE = "(() => { const c = document.querySelector('#pub3 canvas'), g = c && c.getContext('webgl'); return JSON.stringify({on:PUB3.isOpen(), w:c && c.width, cw:c && c.clientWidth, h:c && c.height, ch:c && c.clientHeight, aa:g ? g.getContextAttributes().antialias : null}); })()"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        ctx = await b.new_context(viewport={'width': 412, 'height': 800}, device_scale_factor=2, has_touch=True); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN.replace('#qfix,', '#'))   # (without «#qfix», which holds the level at High: the setting sets it here)
        await pg.evaluate("""(() => { S.tut = 0; S.cash = 50000;
          S.t = Math.round((Date.UTC(2027, 2, 3, 19) - EPOCH) / 6e4); const q = portById(S.boat.port) || PORTS.find(x => x.mottak); S.boat.status = 'port'; S.boat.port = q.id; S.boat.pos = {...q.p}; renderActs(); })()""")
        await pg.wait_for_function("typeof MODELS === 'undefined' || MODELS.done", timeout=120000)
        # the device's 3D on its lowest level, before the pub is opened the first time this page
        lv = await pg.evaluate("G3.quality('low').lvl")
        await pg.evaluate(OPEN); await pg.wait_for_timeout(2500)
        s = json.loads(await pg.evaluate(SIZE))
        print(ok(s['on']), 'puben åpner i 3D', {'lvl': lv, 'on': s['on']})
        print(ok(s['w'] and s['w'] <= s['cw'] + 1 and s['h'] <= s['ch'] + 1), 'laveste nivå: puben tegner én piksel per punkt', s)
        print(ok(s['aa'] is False), 'laveste nivå: puben uten multisampling', {'antialias': s['aa']})
        # a higher level: two pixels a point again, as before
        await pg.evaluate("G3.quality('high')"); await pg.wait_for_timeout(800)
        s2 = json.loads(await pg.evaluate(SIZE))
        print(ok(s2['w'] and abs(s2['w'] - 2 * s2['cw']) <= 1), 'høyere nivå: to piksler per punkt som før', s2)
        await pg.evaluate("PUB3.close()")
        print(ok(not errs), 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
