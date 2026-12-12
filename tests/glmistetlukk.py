"""The chart plotter could not be closed after the 3D view was lost in play (tilbakemelding #1157, a Samsung Galaxy Tab S7 FE upright):
a lost WebGL context sends the game to the chart, and when the browser did not give the context back (or gave it back within ten minutes
of the last reload), «Lukk» only said «3D-visning støttes ikke på denne enheten» and the chart stayed. Now a tap on «Lukk» after a lost
context saves the game and loads the page again, which builds the 3D view anew; the tap is the player's own, so it cannot loop.
The context is lost with WEBGL_lose_context, as the driver loses it: once never given back, once given back within ten minutes of the
last reload (the view then does not reload by itself). First a tap with the 3D view whole, which closes the chart as before."""
from _env import boot, GAME3D_MIN
import asyncio, json
from playwright.async_api import async_playwright


def check(c, what, data=None):
    print(('OK   ' if c else 'FEIL ') + what + ('' if c or data is None else '  ' + json.dumps(data, ensure_ascii=False)[:400]), flush=True)


async def run(b, restore):
    """restore: the browser gives the context back, within ten minutes of the last reload, so the view does not reload by itself"""
    tag = ' (konteksten gitt tilbake)' if restore else ''
    ctx = await b.new_context(viewport={'width': 411, 'height': 923}, has_touch=True, is_mobile=True, device_scale_factor=2)
    pg = await ctx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    await boot(pg, GAME3D_MIN)
    await pg.wait_for_function("document.body.classList.contains('v3d')", timeout=120000)
    await pg.evaluate("(() => { S.tut = 0; const b = S.boat; b.status = 'idle'; b.port = null; b.pos = {...tutField().p}; b.v = 0; renderActs(); })()")
    await pg.wait_for_timeout(500)
    async def tap_close():
        c = await pg.evaluate("(() => { const r = $('ecClose').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()")
        await pg.touchscreen.tap(c[0], c[1])
    if not restore:
        # «Lukk» with the 3D view whole closes the chart as before, with no reload
        await pg.evaluate("openPlotter(); window.__glt = 1"); await pg.wait_for_timeout(400)
        await tap_close(); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("({v3d:document.body.classList.contains('v3d'), same:window.__glt === 1})")
        check(r['v3d'] and r['same'], '«Lukk» med 3D-visningen hel lukker kartet som før, uten å laste siden', r)
    # the save is marked in sessionStorage, which lives through the reload
    await pg.evaluate("(() => { sessionStorage.removeItem('glt_saved'); sessionStorage.setItem('dsb_gl_reload', String(Date.now())); const s0 = window.save; window.save = function(){ try { sessionStorage.setItem('glt_saved', '1'); } catch (e){} return s0.apply(this, arguments); }; })()")
    await pg.evaluate("(() => { const c = $('gl'), gl = c.getContext('webgl2') || c.getContext('webgl'); window.__lc = gl.getExtension('WEBGL_lose_context'); __lc.loseContext(); })()")
    await pg.wait_for_function("document.body.classList.contains('vplot')", timeout=10000)
    if restore:
        await pg.evaluate("__lc.restoreContext()"); await pg.wait_for_timeout(1500)
    check(await pg.evaluate("document.body.classList.contains('vplot')"), 'en tapt kontekst under spill sender spillet til kartplotteren, og det står der' + tag)
    await pg.evaluate("window.__glt = 1")
    await tap_close()
    reloaded = False
    for _ in range(20):
        await pg.wait_for_timeout(250)
        try:
            if await pg.evaluate("window.__glt !== 1"): reloaded = True; break
        except Exception:
            reloaded = True; break
    v3d = False
    if not reloaded:
        v3d = await pg.evaluate("document.body.classList.contains('v3d')")
    check(reloaded or v3d, '«Lukk» etter en tapt kontekst lukker kartet: spillet lastes på nytt (eller 3D kommer tilbake)' + tag, {'reloaded': reloaded, 'v3d': v3d, 'toast': None if reloaded else await pg.evaluate("($('toast') || {}).textContent")})
    if reloaded:
        await pg.wait_for_load_state('load')
        saved = await pg.evaluate("sessionStorage.getItem('glt_saved')")
        check(saved == '1', 'spillet ble lagret før siden ble lastet på nytt' + tag, saved)
    check(not errs, 'ingen sidefeil' + tag, errs[:3])
    await ctx.close()


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        await run(b, False)
        await run(b, True)
        await b.close()

asyncio.run(main())
