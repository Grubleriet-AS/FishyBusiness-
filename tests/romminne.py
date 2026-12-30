"""The rooms with a WebGL canvas of their own let go of their picture memory when they are closed (klynge:161ab007, 29.12.2026). Father's
naust (ui/09c-naust3d.js, opened for every new player by the first trip's guide) and the pub (ui/09b-pub.js) lie as hidden canvases over
the game once they have been open. The view of the sea makes its canvas 1 x 1 when it is hidden (G3.show); these two kept theirs at the
screen's full size, multisampled, for as long as the page lived, on top of the sea's: on an iPhone some 1.6 million pixels each.
This shows the memory being given back, not the crash on an iPhone, which cannot be run here: nothing here says that this memory is why
those pages stopped.
Checks, for each room, on an iPhone's screen (430 x 932, 3x): open, its canvas has the screen's size and a picture; closed, it is 1 x 1; opened
again, the size and the picture are back; the same after five rounds; the 3D view comes back; no page errors. Prints OK or FEIL."""
import asyncio, json
from playwright.async_api import async_playwright
from _env import GAME3D_MIN, boot


def check(c, what, extra=''): print(('OK  ' if c else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


ROOMS = [('naustet', '#naust3', "NAUST3D.open()", "NAUST3D.close()", "NAUST3D.isOpen()"),
         ('puben', '#pub3', "doAct({dataset:{act:'pub'}, disabled:false})", "PUB3.close()", "PUB3.isOpen()")]
# the canvas' size, and in the frame it is drawn (after the room's own, asked for before this) how much its picture varies
LOOK = """(sel) => new Promise(done => { const cv = document.querySelector(sel + ' canvas'); let k = 0;
  const f = () => { if (++k < 4) return requestAnimationFrame(f); const c = document.createElement('canvas'); c.width = 32; c.height = 64; const g = c.getContext('2d'); g.drawImage(cv, 0, 0, 32, 64);
    const d = g.getImageData(0, 0, 32, 64).data, set = new Set(); for (let i = 0; i < d.length; i += 4) set.add((d[i] >> 3) + ',' + (d[i + 1] >> 3) + ',' + (d[i + 2] >> 3)); const gl = cv.getContext('webgl');
    done({w:cv.width, h:cv.height, vil:[Math.round(cv.clientWidth * Math.min(2, devicePixelRatio)), Math.round(cv.clientHeight * Math.min(2, devicePixelRatio))], farger:set.size, samples:gl.getParameter(gl.SAMPLES)}); };
  requestAnimationFrame(f); })"""
SIZE = "(sel) => { const c = document.querySelector(sel + ' canvas'); return [c.width, c.height]; }"
whole = lambda s: s['w'] > 400 and s['h'] > 400 and [s['w'], s['h']] == s['vil'] and s['farger'] > 40


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        pg = await (await b.new_context(viewport={'width': 430, 'height': 932}, device_scale_factor=3, has_touch=True)).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        await pg.wait_for_function("typeof MODELS === 'undefined' || MODELS.done", timeout=120000)
        await pg.evaluate("""(async () => { const F = portById('finnsnes'); await mapNeed(F.p, MAPD.simR); S.home = 'finnsnes'; S.naust = null; naustSite(); S.tut = 0; S.cash = 50000;
          S.t = Math.round((Date.UTC(2027, 2, 3, 19) - EPOCH) / 6e4); S.plan = null; S.draft = []; dock('finnsnes', 'naust'); renderActs(); if (G3.isActive()) G3.show(false); })()""")
        for name, sel, op, cl, isop in ROOMS:
            await pg.evaluate(op); await pg.wait_for_timeout(2500); s = await pg.evaluate(LOOK, sel)
            check(await pg.evaluate(isop) and whole(s), name + ': åpent har rommet skjermens størrelse og et bilde', s)
            await pg.evaluate(cl); z = await pg.evaluate(SIZE, sel)
            check(not await pg.evaluate(isop) and z == [1, 1], name + ': lukket slipper rommet bildeminnet (1 x 1)', z)
            for _ in range(5):
                await pg.evaluate(op); await pg.wait_for_timeout(400); await pg.evaluate(cl); await pg.wait_for_timeout(100)
            await pg.evaluate(op); await pg.wait_for_timeout(1000); s = await pg.evaluate(LOOK, sel)
            check(await pg.evaluate(isop) and whole(s), name + ': åpnet igjen er størrelsen og bildet tilbake', s)
            await pg.evaluate(cl); z = await pg.evaluate(SIZE, sel)
            check(z == [1, 1], name + ': lukket igjen, sluppet igjen', z)
        await pg.evaluate("() => G3.show(true)")
        await pg.wait_for_function("G3.isActive() && document.getElementById('gl').width > 1", timeout=240000); await pg.wait_for_timeout(3000)
        check(await pg.evaluate("G3._debug.glErr()") == 0, '3D-bildet av sjøen går etterpå, uten GL-feil')
        check(errs == [], 'sidefeil', errs[:5])
        await b.close()

asyncio.run(main())
