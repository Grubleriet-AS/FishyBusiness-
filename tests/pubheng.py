# A device that stopped with the pub on the screen (tilbakemelding #1969: a phone hung on the way in, time after time). Its page never
# says goodbye, so here what the storage holds while the pub is open is given to a new device's page, its beat made a minute old. The next page must open the light room (one pixel a point, no multisampling, the people still), the one after a stop in
# that the flat picture; a visit ended properly, one put in the background and a level chosen by hand leave the pub as it was.
import asyncio, json
from playwright.async_api import async_playwright
from _env import *
ok = lambda c: 'OK  ' if c else 'FEIL'
URL = GAME3D_MIN.replace('#qfix,', '#')   # («#qfix» holds the level; the memory is for auto)
OPEN = "doAct({dataset:{act:'pub'}, disabled:false})"
ROOM = """(() => { const c = document.querySelector('#pub3 canvas'), g = c && c.getContext('webgl'), u = document.getElementById('pubUI');
  return {on:PUB3.isOpen(), flat:!!u && !u.hidden, k:c && c.clientWidth ? +(c.width / c.clientWidth).toFixed(2) : null, aa:g ? g.getContextAttributes().antialias : null, folk:PUB3.folk.mode}; })()"""
# (what the device has kept, a minute later: the time the phone takes to start again)
KEPT = "(() => { const o = JSON.parse(localStorage.getItem('dsb_pub_alive') || '{}'); for (const k in o.a || {}) o.a[k][0] -= 60000; return JSON.stringify(o); })()"
HIDE = "(() => { Object.defineProperty(document, 'hidden', {configurable:true, get:() => true}); document.dispatchEvent(new Event('visibilitychange')); })()"

async def page(b, errs, kept=None, q='auto'):
    ctx = await b.new_context(viewport={'width': 412, 'height': 800}, device_scale_factor=2, has_touch=True)
    if kept: await ctx.add_init_script("localStorage.setItem('dsb_pub_alive', %s)" % json.dumps(kept))
    pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    await boot(pg, URL)
    await pg.wait_for_function("typeof MODELS === 'undefined' || MODELS.done", timeout=120000)
    # (the level at High and the world's own steps held, so what is seen is the pub's memory alone)
    await pg.evaluate("""q => { S.tut = 0; S.cash = 50000; S.settings.q3d = q; const Q = G3._debug.QUAL; Object.defineProperty(Q, 'lvl', {configurable:true, get:() => 2, set(){}});
      S.t = Math.round((Date.UTC(2027, 2, 3, 19) - EPOCH) / 6e4); const p = portById(S.boat.port) || PORTS.find(x => x.mottak); S.boat.status = 'port'; S.boat.port = p.id; S.boat.pos = {...p.p}; renderActs(); }""", q)
    return pg

async def visit(pg):
    await pg.evaluate(OPEN); await pg.wait_for_timeout(1800); return await pg.evaluate(ROOM)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        errs = []; full = lambda r: r['on'] and r['k'] == 2 and r['aa'] is True
        pg = await page(b, errs); r = await visit(pg)
        print(ok(full(r)), 'første besøk: rommet som før', r)
        dead1 = await pg.evaluate(KEPT)                                   # the phone stops here
        await pg.evaluate("PUB3.close()"); left = await pg.evaluate(KEPT)
        await pg.evaluate(OPEN); await pg.wait_for_timeout(1500); await pg.evaluate(HIDE); hid = await pg.evaluate(KEPT)
        print(ok('"p' not in left and '"p' not in hid), 'gått ut, eller lagt i bakgrunnen: ikke noe stopp å huske', left, hid)
        await pg.context.close()
        pg = await page(b, errs, dead1); r = await visit(pg)
        print(ok(r['on'] and r['k'] == 1 and r['aa'] is False and r['folk'] == 'still'), 'stoppet i puben: neste besøk er det lette rommet', r)
        dead2 = await pg.evaluate(KEPT); await pg.context.close()
        pg = await page(b, errs, dead2); r = await visit(pg)
        print(ok(r['flat'] and not r['on']), 'stoppet i det lette rommet også: det enkle bildet', r)
        await pg.context.close()
        pg = await page(b, errs, dead2, 'high'); r = await visit(pg)
        print(ok(full(r)), 'et nivå valgt for hånd er urørt', r)
        await pg.evaluate("PUB3.close(); S.settings.q3d = 'auto'; const o = JSON.parse(localStorage.getItem('dsb_pub_alive') || '{}'); o.t = Date.now() - 8 * 864e5; localStorage.setItem('dsb_pub_alive', JSON.stringify(o))")
        r = await visit(pg)
        print(ok(r['on'] and r['k'] == 2), 'etter en uke prøves rommet igjen', r)
        print(ok(not errs), 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
